.PHONY: build 3mf test check render web manifest clean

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

web: render
	python3 renders/make_web.py --src images --dst renders/web --formats webp,png

manifest: web
	python3 scripts/make_web_manifest.py --web-dir renders/web --out renders/web/web-manifest.json

clean:
	rm -f stl/*.stl stl/*.3mf
