.PHONY: tests verify

tests:
	pytest --ignore-glob='*_acceptance_*.py'

verify:
	qed verify specs
