local DOCS_DIR = os.getenv("DOCS_DIR")
local plugin_dir = DOCS_DIR and (DOCS_DIR .. "/SARCTIANN/LuaCode/custom_plugins/sarc-lang.nvim/") or nil

-- Loaded eagerly: the plugin registers the `sarc` filetype itself, so a
-- FileType-based lazy trigger would deadlock.
local plugin_spec = {
  --- @module "sarc"
  {
    "Sarctiann/sarc-lang.nvim",
    name = "sarc-lang.nvim",
    main = "sarc",
    --- @type Sarc-lang.Config
    opts = {},
  },
  {
    "nvim-lualine/lualine.nvim",
    opts = function(_, opts)
      local target = opts.sections.lualine_x or opts.sections.lualine_y
      if target then
        table.insert(target, require("sarc.adapters.lualine").section())
      end
    end,
  },
}

if plugin_dir and vim.fn.isdirectory(plugin_dir) == 1 then
  plugin_spec[1].dev = true
  plugin_spec[1].dir = plugin_dir
end

return plugin_spec
