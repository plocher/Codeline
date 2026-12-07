# One command builds everything and runs every functional scenario on a host:
#
#     make check
#
# scenarios/*.cpp  each is a program with its own main(); built into build/
# scenarios/*.py   each is run from the repository root through uv, which
#                  installs what pyproject.toml lists on first use
#
# The layout model derivation (tools/layout_model, tools/railroad), harvested from
# FieldUnit-Subdivision, comes with its own two suites, run after the scenarios:
# schema/layout-model/rules/features   the model rules as behave features
#                  (behave, the functional test form for the layout model;
#                  a dev dependency in pyproject.toml)
# tests/layout_model                   the donor's unittest tests of the derivation
#                  against a frozen fixture; they also check the feature registry
#
# The KiCad importer (tools/layout_compiler, tools/kicad_services), harvested from the
# same donor, has the same two forms, run last:
# tools/layout_compiler/features       how a drawing becomes facts, as behave features;
#                  corpus/ imports the SPCoast drawing at its pinned commit and needs
#                  kicad-cli and the Railroad repository (skipped without them)
# tests/layout_compiler                unit tests of the importer's implementation
#                  details, and the gate of its diagnostic registry
#
# Everything under src/ is header-only C++17 for now, except the host's main
# (src/codeline_host.cpp), the one program linked with libmosquitto.
#
# build/<Station>.station  a station's chart and plant, written from the project
#                          file by tools/station_file.py; scenarios and the host
#                          read it
# build/<Station>.panel.json, build/panels.json
#                          what the on-screen panel (web/) shows, written from the
#                          project file by tools/panel_file.py

CXX      ?= clang++
CXXFLAGS ?= -std=c++17 -Wall -Wextra -Werror -fno-exceptions -fno-rtti -g
INCLUDES := -I src -I scenarios
PYTHON   ?= uv run --quiet python

HEADERS      := $(shell find src scenarios -name '*.h')
CPP_SOURCES  := $(wildcard scenarios/*.cpp)
CPP_PROGRAMS := $(patsubst scenarios/%.cpp,build/%,$(CPP_SOURCES))
PY_SCENARIOS := $(wildcard scenarios/*.py)
STATIONS     := build/Corporal.station build/Sargent.station build/Luchessa.station
PROJECT      := tools/spcoast.layout.json
LAYOUT_RULES := schema/layout-model/rules/features
IMPORT_RULES := tools/layout_compiler/features

# libmosquitto, for build/codeline_host only (Homebrew's prefix by default).
MOSQUITTO_PREFIX ?= /opt/homebrew
MOSQUITTO_CFLAGS ?= -I$(MOSQUITTO_PREFIX)/include
MOSQUITTO_LIBS   ?= -L$(MOSQUITTO_PREFIX)/lib -lmosquitto

.PHONY: check build clean

check: build
	@fail=0; \
	for p in $(CPP_PROGRAMS); do echo "$$p"; $$p || fail=1; done; \
	for s in $(PY_SCENARIOS); do echo "$$s"; $(PYTHON) $$s || fail=1; done; \
	echo "$(LAYOUT_RULES) (behave)"; \
	(cd $(LAYOUT_RULES) && $(PYTHON) -m behave --no-color --format progress --tags='not @pending') || fail=1; \
	echo "tests/layout_model (unittest)"; \
	$(PYTHON) -m unittest discover -s tests/layout_model -t . || fail=1; \
	echo "$(IMPORT_RULES) (behave)"; \
	(cd $(IMPORT_RULES) && $(PYTHON) -m behave --no-color --format progress --tags='not @pending') || fail=1; \
	echo "tests/layout_compiler (unittest)"; \
	$(PYTHON) -m unittest discover -s tests/layout_compiler -t . || fail=1; \
	if [ $$fail -eq 0 ]; then echo "ALL SCENARIOS PASSED"; else echo "SCENARIOS FAILED"; exit 1; fi

build: $(STATIONS) $(CPP_PROGRAMS) build/codeline_host build/panels.json

build/%.station: tools/station_file.py tools/codeline_chart.py $(PROJECT)
	@mkdir -p build
	$(PYTHON) tools/station_file.py $(PROJECT) --station $* > $@.tmp && mv $@.tmp $@

# The on-screen panel (web/) reads only these. build/panels.json lists the stations that derive
# and is written together with every station's panel file; the pattern rule writes one.
PANEL_TOOLS := tools/panel_file.py tools/trackplan.py tools/station_file.py tools/codeline_chart.py

build/panels.json: $(PANEL_TOOLS) $(PROJECT)
	@mkdir -p build
	$(PYTHON) tools/panel_file.py $(PROJECT) --all build

build/%.panel.json: $(PANEL_TOOLS) $(PROJECT)
	@mkdir -p build
	$(PYTHON) tools/panel_file.py $(PROJECT) --station $* > $@.tmp && mv $@.tmp $@

# A second station beside Sargent for scenarios/shared_appliance.cpp (each has its own 01T).
build: build/Christopher.station

build/codeline_host: src/codeline_host.cpp $(HEADERS)
	@mkdir -p build
	$(CXX) $(CXXFLAGS) $(INCLUDES) $(MOSQUITTO_CFLAGS) $< -o $@ $(MOSQUITTO_LIBS)

build/%: scenarios/%.cpp $(HEADERS)
	@mkdir -p build
	$(CXX) $(CXXFLAGS) $(INCLUDES) $< -o $@

clean:
	rm -rf build

run:
	cd /Users/jplocher/Dropbox/workspace/Codeline && uv run python tools/run_layout.py

tunnel:
	cloudflared tunnel --config ~/.cloudflared/codeline.json run

