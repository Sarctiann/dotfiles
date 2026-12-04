local DOCS_DIR = os.getenv("DOCS_DIR")
local plugin_dir = DOCS_DIR and (DOCS_DIR .. "/SARCTIANN/LuaCode/custom_plugins/cli-integration.nvim/") or nil

local gemini_utils = require("utils.gemini_utils")
local opencode_utils = require("utils.opencode_utils")
local claude_utils = require("utils.claude_utils")

local is_company_project = claude_utils.is_company_project()

local claude_cfg = claude_utils.get_claude_config_dir()
local claude_op = {
  name = "Claude",
  cli_cmd = claude_utils.get_cli_cmd(),
  env = { CLAUDE_CONFIG_DIR = claude_cfg },
  cli_ready_flags = { search_for = "Claude Code", from_line = 1, lines_amt = 10 },
  start_doing = function(visual_text, actions)
    require("cli-integration.hooks").insert_current_path_or_explain_selection()(visual_text, actions, "Claude")
  end,
  on_open = function(_, _)
    claude_utils.on_open_claude(claude_cfg)
  end,
  format_paths = function(paths, actions)
    if #paths == 0 or #paths[1] == 0 then
      return
    end
    if #paths == 1 then
      actions.send_keys("@" .. paths[1] .. " ")
    else
      actions.for_each_path(function(path)
        actions.send_keys("@" .. path)
        actions.send_line()
      end)
    end
  end,
  on_ask_submit = function(data, actions)
    if data.selection then
      actions.send_line("```")
      actions.send_keys("@" .. data.relative_file)
      actions.wait(500)
      actions.send_keys("<CR>")
      actions.send_line(" L" .. data.start_line .. "-L" .. data.end_line)
      actions.send_line(data.selection)
      actions.send_line("```")
    else
      actions.send_keys("@" .. data.relative_file)
      actions.wait(500)
      actions.send_keys("<CR>")
      actions.send_line(" L" .. data.start_line)
    end
    actions.send_line()
    actions.send_line(data.question)
    actions.submit()
  end,
  keep_open = false,
  window_width = 50,
  terminal_keys = {
    terminal_mode = {
      normal_mode = { "<M-q>" },
      insert_file_path = { "<C-o>" },
      insert_all_buffers = { "<C-o><C-o>" },
    },
  },
}

local function claude_keys_for(new_session_key, sessions_key, login_key)
  return {
    {
      new_session_key,
      function()
        claude_utils.new_session()
      end,
      desc = "Claude New Session",
      silent = true,
      mode = { "n", "v" },
    },
    {
      sessions_key,
      nil,
      desc = " Claude Code Sessions",
      silent = true,
    },
    {
      sessions_key .. "c",
      function()
        claude_utils.resume_last_session()
      end,
      desc = "Claude Resume Latest",
      silent = true,
    },
    {
      sessions_key .. "s",
      function()
        claude_utils.manage_claude_sessions(false, claude_cfg)
      end,
      desc = "Claude Session Manager",
      silent = true,
    },
    {
      sessions_key .. "d",
      function()
        claude_utils.delete_all_claude_sessions(claude_cfg)
      end,
      desc = "Claude Delete Project Sessions",
      silent = true,
    },
    {
      sessions_key .. "q",
      function()
        claude_utils.ask_inline()
      end,
      desc = "Claude Ask (inline)",
      mode = { "n", "v" },
    },
    {
      login_key,
      function()
        claude_utils.login()
      end,
      desc = "Claude Re-authenticate",
      silent = true,
    },
  }
end

-- Company projects used to bind <leader>aa/aA to Augment; Claude takes over
-- those slots. Personal projects keep Claude on <leader>ac/aC.
local claude_keys
if is_company_project then
  claude_keys = claude_keys_for("<leader>aa", "<leader>as", "<leader>asa")
else
  claude_keys = claude_keys_for("<leader>ac", "<leader>aC", "<leader>aca")
end

local integration_op
local keys_op = {}

if not is_company_project then
  integration_op = {
    name = "OpenCode",
    -- NOTE: --standalone runs a private server inside the TUI process, so the Neovim MCP
    -- overlay injected via env.OPENCODE_CONFIG applies (see opencode_utils.get_env) and no
    -- separate/background server is started. cli-integration appends resume args
    -- (" -s <id>") as raw text, which `opencode` accepts directly.
    cli_cmd = "opencode --standalone",
    env = opencode_utils.get_env(),
    cli_ready_flags = { search_for = "Ask", from_line = 1, lines_amt = 50 },
    start_doing = function(visual_text, actions)
      require("cli-integration.hooks").insert_current_path_or_explain_selection()(visual_text, actions, "OpenCode")
    end,
    format_paths = function(paths, actions)
      if #paths == 0 or #paths[1] == 0 then
        return
      end
      if #paths == 1 then
        actions.send_keys("@" .. paths[1])
        actions.wait(750)
        actions.send_keys("<CR>")
      else
        actions.for_each_path(function(path)
          actions.send_keys("@" .. path)
          actions.wait(500)
          actions.send_keys("<CR>")
          actions.send_line()
        end)
      end
    end,
    on_ask_submit = function(data, actions)
      if data.selection then
        actions.send_line("```")
        actions.send_keys("@" .. data.relative_file)
        actions.wait(500)
        actions.send_keys("<CR>")
        actions.send_line(" L" .. data.start_line .. "-L" .. data.end_line)
        actions.send_line(data.selection)
        actions.send_line("```")
      else
        actions.send_keys("@" .. data.relative_file)
        actions.wait(500)
        actions.send_keys("<CR>")
        actions.send_line(" L" .. data.start_line)
      end
      actions.send_line()
      actions.send_line(data.question)
      actions.submit()
    end,
    keep_open = false,
    window_width = 50,
    terminal_keys = {
      terminal_mode = {
        normal_mode = { "<M-q>" },
        insert_file_path = { "<C-o>" },
        insert_all_buffers = { "<C-o><C-o>" },
      },
    },
  }

  keys_op = {
    {
      "<leader>aa",
      ":CLIIntegration open_root OpenCode<CR>",
      desc = "OpenCode New Session",
      silent = true,
      mode = { "n", "v" },
    },
    {
      "<leader>aq",
      function()
        require("cli-integration").hooks.ask("OpenCode")
      end,
      desc = "OpenCode Ask (inline)",
      mode = { "n", "v" },
    },
    {
      "<leader>as",
      nil,
      desc = " OpenCode Sessions & Server",
      silent = true,
    },
    {
      "<leader>asc",
      ":CLIIntegration open_root OpenCode --continue<CR>",
      desc = "OpenCode Resume Latest",
      silent = true,
    },
    {
      "<leader>ass",
      function()
        opencode_utils.manage_opencode_sessions(false)
      end,
      desc = "OpenCode Session Manager",
      silent = true,
    },
    {
      "<leader>asd",
      opencode_utils.delete_all_opencode_sessions,
      desc = "OpenCode Delete Project Sessions",
      silent = true,
    },
    {
      "<leader>asi",
      function()
        opencode_utils.show_info()
      end,
      desc = "OpenCode Status",
      silent = true,
    },
    {
      "<leader>ast",
      function()
        opencode_utils.pair(true)
      end,
      desc = "OpenCode Pair Remote (QR)",
      silent = true,
    },
    {
      "<leader>asT",
      function()
        opencode_utils.pair(false)
      end,
      desc = "OpenCode Pair Local (QR)",
      silent = true,
    },
    {
      "<leader>asx",
      opencode_utils.disable_remote,
      desc = "OpenCode Disable Remote Access",
      silent = true,
    },
    {
      "<leader>ask",
      function()
        opencode_utils.inspect_opencode_processes()
      end,
      desc = "OpenCode Inspect Processes",
      silent = true,
    },
  }
end

local integration_list = {}
if integration_op then
  integration_list[#integration_list + 1] = integration_op
end
integration_list[#integration_list + 1] = claude_op
integration_list[#integration_list + 1] = {
  name = "Gemini",
  cli_cmd = "gemini",
  cli_ready_flags = { search_for = "Type your", from_line = 15, lines_amt = 15 },
  start_doing = function(visual_text, actions)
    require("cli-integration.hooks").insert_current_path_or_explain_selection()(visual_text, actions, "Gemini")
  end,
  format_paths = function(paths, actions)
    if #paths == 0 or #paths[1] == 0 then
      return
    end
    actions.send_keys("@" .. paths[1] .. " ")
  end,
  window_width = 50,
}

local plugin_spec = {
  --- @module 'cli-integration'
  {
    "Sarctiann/cli-integration.nvim",
    cmd = "CLIIntegration",
    --- @type Cli-Integration.Config
    opts = {
      debug = false,
      window_features = {
        auto_insert = true,
        buffer_lock = true,
        dynamic_resize = true,
        fullscreen = true,
        nav_keymaps = true,
        start_insert_on_click = true,
      },
      show_help_on_open = true,
      new_lines_amount = 1,
      start_insert_on_click = true,
      adapters = {
        bufferline = true,
      },
      list_buffer = false,
      window_width = 50,
      window_padding = 1,
      terminal_keys = {
        terminal_mode = {
          normal_mode = { "<M-q>" },
          insert_file_path = { "<C-p>" },
          insert_all_buffers = { "<C-p><C-p>" },
          new_lines = { "<S-CR>" },
          submit = { "<C-s>", "<C-CR>" },
          enter = { "<CR>" },
          help = { "<M-?>", "??", "\\\\" },
          toggle_fullscreen = { "<C-w>" },
        },
        normal_mode = {
          hide = { "<Esc>" },
          toggle_fullscreen = { "<C-f>" },
        },
      },
      integrations = integration_list,
    },
    keys = vim.list_extend(
      {
        {
          "<leader>a",
          nil,
          desc = "AI",
          silent = true,
          mode = { "n", "v" },
        },
      },
      vim.list_extend({
        {
          "<leader>ag",
          ":CLIIntegration open_root Gemini<CR>",
          desc = "Gemini New Session",
          silent = true,
          mode = { "n", "v" },
        },
        {
          "<leader>aG",
          nil,
          desc = " Gemini Sessions",
          silent = true,
        },
        {
          "<leader>aGc",
          ":CLIIntegration open_root Gemini --resume latest<CR>",
          desc = "Gemini Resume Latest",
          silent = true,
        },
        {
          "<leader>aGs",
          function()
            gemini_utils.manage_gemini_sessions(false)
          end,
          desc = "Gemini Session Manager",
          silent = true,
        },
        {
          "<leader>aGd",
          gemini_utils.delete_all_gemini_sessions,
          desc = "Gemini Delete Project Sessions",
          silent = true,
        },
        {
          "<leader>aGq",
          function()
            require("cli-integration").hooks.ask("Gemini")
          end,
          desc = "Gemini Ask (inline)",
          silent = true,
          mode = { "n", "v" },
        },
      }, vim.list_extend(claude_keys, keys_op))
    ),
  },
}

if plugin_dir and vim.fn.isdirectory(plugin_dir) == 1 then
  plugin_spec[1].dev = true
  plugin_spec[1].dir = plugin_dir
end

return plugin_spec
