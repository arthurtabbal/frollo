return {
  {
    "nvim-tree/nvim-tree.lua",
    opts = {
      view = { width = 20 },
    },
  },

  {
    "stevearc/conform.nvim",
    -- event = 'BufWritePre', -- uncomment for format on save
    opts = require "configs.conform",
  },

  -- These are some examples, uncomment them if you want to see them work!
  {
    "neovim/nvim-lspconfig",
    config = function()
      require "configs.lspconfig"
    end,
  },

  -- test new blink
  -- { import = "nvchad.blink.lazyspec" },

  {
    "nvim-treesitter/nvim-treesitter",
    branch = "master", -- compatible with Neovim 0.10/0.11
    lazy = false, -- queries must be available before FileType starts the highlighter
    main = "nvim-treesitter.configs",
    build = ":TSUpdate",
    opts = {
      ensure_installed = {
        "lua", "luadoc", "printf", "vim", "vimdoc",
        "svelte", "html", "css", "javascript", "typescript", "tsx",
      },
      highlight = { enable = true },
    },
  },
}
