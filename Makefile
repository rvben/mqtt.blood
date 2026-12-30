BLOOD ?= blood
COMPILER := $(abspath $(shell command -v $(BLOOD)))
export BLOOD_JOBS ?= 2

.PHONY: check lint test example outside installed

# A full validation executes each test, even when the compiler has a verdict.
check: export BLOOD_NO_VERDICT_CACHE := 1
check: lint test example

# Persist just this workspace's test database between trusted checkouts.
.PHONY: test-cached
test-cached:
	@case "$(TEST_DB)" in /*) ;; *) echo "set TEST_DB to an absolute path for this checkout" >&2; exit 2;; esac
	BLOOD_DB="$(TEST_DB)" $(BLOOD) test . --timeout 120

lint:
	$(BLOOD) check .
	$(BLOOD) lint .
	cd example && $(COMPILER) check .

test:
	$(BLOOD) test . --timeout 120

example:
	mkdir -p .build
	cd example && $(COMPILER) build example.main --dev -o ../.build/example
	.build/example > .build/actual.txt
	diff -u example/expected.txt .build/actual.txt
	cat .build/actual.txt

outside installed:
	./scripts/consumer.sh "$@" "$(BLOOD)"

.PHONY: interop
interop:
	mkdir -p .build
	cd interop && $(COMPILER) build interop.main --dev -o ../.build/interop
	python3 -B interop/check.py .build/interop

# Exercise the selected compiler even when the workspace pins a different version.
.PHONY: compat
compat: export BLOOD_TOOLCHAIN := local
compat: export BLOOD_NO_VERDICT_CACHE := 1
compat:
	$(BLOOD) --version
	$(MAKE) -j1 check
