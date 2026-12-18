# Python CLI conventions

- Use `dav_tools.argument_parser` for command-line arguments. Set the description with `argument_parser.set_description()`, register options with `argument_parser.add_argument()`, and read `argument_parser.args`.
- Use `dav_tools.messages` for user-facing status, warning, and error messages. Keep machine-readable output free of formatting.
