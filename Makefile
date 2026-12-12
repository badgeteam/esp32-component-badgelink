# General targets

.PHONY: all
all: format

# Formatting

.PHONY: format
format:
	find . -path ./nanopb -prune -o -name 'badgelink.pb.*' -prune -o \( -iname '*.h' -o -iname '*.c' -o -iname '*.cpp' \) -print | xargs clang-format -i

.PHONY: protobuf
protobuf:
	./nanopb/generator/nanopb_generator.py badgelink.proto
	protoc --python_out=tools/libraries --pyi_out=tools/libraries --proto_path=. badgelink.proto
	$(MAKE) format

