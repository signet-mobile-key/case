.PHONY: build 3mf test check render web bundle clean

build:
	bash scripts/build.sh

3mf: build
	python3 scripts/make_3mf.py

test: build
	python3 -m unittest discover -s tests -v

check:
	python3 scripts/check.py --all

render:
	bash scripts/render.sh

web: build
	bash scripts/render_web.sh

bundle:
	python3 scripts/make_web_bundle.py --web-dir renders/web --out-dir dist --version "$${VERSION:-local}"

clean:
	rm -f stl/*.stl stl/*.3mf
