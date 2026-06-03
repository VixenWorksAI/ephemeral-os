.PHONY: all build configure clean test python-test

BUILD_DIR := build
CMAKE_FLAGS := -DCMAKE_BUILD_TYPE=Release

all: build

configure:
	cmake -B $(BUILD_DIR) $(CMAKE_FLAGS)

build: configure
	cmake --build $(BUILD_DIR)

clean:
	rm -rf $(BUILD_DIR)

test: build
	cmake --build $(BUILD_DIR) --target test

python-test:
	pytest tests/

bootstrap-template:
	cookiecutter template/ --output-dir output/
