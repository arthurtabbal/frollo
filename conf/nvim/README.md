This is Frollo's optional NvChad configuration for Neovim 0.10 and 0.11.
It includes Tree-sitter highlighting for Svelte, TypeScript, JavaScript, HTML, and CSS.
The Tree-sitter plugin is pinned to its `master` branch because its `main` branch requires Neovim 0.12.

After copying this directory to `~/.config/nvim`, run `nvim --headless '+Lazy! sync' +qa`.
If language parsers are still missing, open Neovim and run `:TSInstallSync svelte html css javascript typescript tsx`.
