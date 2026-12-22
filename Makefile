.PHONY: build test check render clean

build:
	bash scripts/build.sh

test: build
	python3 -m unittest discover -s tests -v

check:
	python3 scripts/check.py --all

render:
	bash scripts/render.sh

clean:
	rm -f stl/*.stl
