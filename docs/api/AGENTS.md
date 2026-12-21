# Data Descriptor API guide maintenance

Follow the [parent documentation guide](../AGENTS.md) and
[package instructions](../../src/data_descriptor/AGENTS.md). Verify package
exports in [the initializer](../../src/data_descriptor/__init__.py) and
signatures and result types in the owning modules.

Keep descriptor metadata checks, actual local file verification, figure
outputs, and publication evidence distinct. Use the public synthetic
example for explanatory material and follow the [offline verification
guide](../verification.md) and the [figure generation guide](../manuscript/figures/README.md)
for existing checks and output ownership.
