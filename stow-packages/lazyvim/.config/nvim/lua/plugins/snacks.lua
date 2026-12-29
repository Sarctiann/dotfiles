local win_width = vim.o.columns
local logo_padding = string.rep(" ", math.floor(win_width / 4))

local logo = [[
{padding}
{padding}
{padding} ███████╗ █████╗ ██████╗  ██████╗   ███╗   ██╗██╗   ██╗██╗███╗   ███╗
{padding} ██╔════╝██╔══██╗██╔══██╗██╔════╝   ████╗  ██║██║   ██║██║████╗ ████║
{padding} ███████╗███████║██████╔╝██║        ██╔██╗ ██║██║   ██║██║██╔████╔██║
{padding} ╚════██║██╔══██║██╔══██╗██║        ██║╚██╗██║╚██╗ ██╔╝██║██║╚██╔╝██║
{padding} ███████║██║  ██║██║  ██║╚██████╗██╗██║ ╚████║ ╚████╔╝ ██║██║ ╚═╝ ██║
{padding} ╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝╚═╝╚═╝  ╚═══╝  ╚═══╝  ╚═╝╚═╝     ╚═╝
{padding} {greet}
]]

local function get_day()
  return ", Have a nice " .. os.date("%A") .. "!\n"
end
local sub_header = "\n\nWelcome " .. os.getenv("USER"):lower():gsub("^%l", string.upper) .. get_day()

local function cycle_win(picker, dir)
  local slots = {
    { name = "input", win = picker.input.win.win },
    { name = "list", win = picker.list.win.win },
    { name = "preview", win = picker.preview.win.win },
  }
  local wins = {}
  for _, slot in ipairs(slots) do
    if slot.win and vim.api.nvim_win_is_valid(slot.win) then
      wins[#wins + 1] = slot
    elseif slot.name == "preview" and picker.layout and picker.layout:is_hidden("preview") then
      wins[#wins + 1] = slot
    end
  end
  if #wins == 0 then
    return
  end
  local current = vim.api.nvim_get_current_win()
  local idx = 0
  for i, slot in ipairs(wins) do
    if slot.win == current then
      idx = i
      break
    end
  end
  local target
  if idx == 0 then
    target = dir > 0 and wins[1] or wins[#wins]
  else
    target = wins[((idx - 1 + dir) % #wins) + 1]
  end
  local known = { input = true, list = true, preview = true }
  if known[target.name] then
    picker:focus(target.name, { show = true })
  else
    vim.api.nvim_set_current_win(target.win)
  end
end

return {
  "folke/snacks.nvim",
  opts = {
    picker = {
      actions = {
        cycle_win_next = function(picker)
          cycle_win(picker, 1)
        end,
        cycle_win_prev = function(picker)
          cycle_win(picker, -1)
        end,
      },
      -- <leader>sg (live grep): hits from files of the same type as the buffer
      -- the picker was opened from come first; the rest keep the default order.
      sources = {
        grep = {
          -- the transform runs in an async fast-event context, so it may only do
          -- string work: the current buffer's extension is captured here instead.
          config = function(o)
            local name = vim.api.nvim_buf_get_name(vim.api.nvim_get_current_buf())
            local ext = name:match("%.([^./\\]+)$") or ""
            o.transform = function(item)
              local iext = item.file and item.file:match("%.([^./\\]+)$") or ""
              item.same_ext = (ext ~= "" and iext == ext) and 1 or 0
              return item
            end
            return o
          end,
          -- live grep keeps matcher.pattern empty (rg does the filtering), so the
          -- sorter only runs with sort_empty on; order inside each group stays rg's.
          matcher = { sort_empty = true },
          sort = { fields = { "same_ext:desc", "idx" } },
        },
      },
      win = {
        input = {
          keys = {
            ["<C-l>"] = { "cycle_win_next", mode = { "i", "n" } },
            ["<C-h>"] = { "cycle_win_prev", mode = { "i", "n" } },
          },
        },
        list = {
          keys = {
            ["<C-l>"] = "cycle_win_next",
            ["<C-h>"] = "cycle_win_prev",
          },
        },
        preview = {
          keys = {
            ["<C-l>"] = "cycle_win_next",
            ["<C-h>"] = "cycle_win_prev",
          },
        },
      },
    },
    words = { enabled = false }, -- avoids nvim_buf_clear_namespace on terminal buffers (cursor jump in floating terminals)
    dashboard = {
      preset = {
        pick = function(cmd, opts)
          return LazyVim.pick(cmd, opts)()
        end,
        header = (logo:gsub("{(%w+)}", { greet = sub_header, padding = logo_padding })),
        -- stylua: ignore
        ---@type snacks.dashboard.Item[]
        keys = {
          { icon = " ", key = "f", desc = "Find File", action = ":lua Snacks.dashboard.pick('files')" },
          { icon = " ", key = "n", desc = "New File", action = ":ene | startinsert" },
          { icon = " ", key = "g", desc = "Find Text", action = ":lua Snacks.dashboard.pick('live_grep')" },
          { icon = " ", key = "r", desc = "Recent Files", action = ":lua Snacks.dashboard.pick('oldfiles')" },
          { icon = " ", key = "c", desc = "Config", action = ":lua Snacks.dashboard.pick('files', {cwd = vim.fn.stdpath('config')})" },
          { icon = " ", key = "s", desc = "Restore Session", section = "session" },
          { icon = " ", key = "x", desc = "Lazy Extras", action = ":LazyExtras" },
          { icon = "󰒲 ", key = "l", desc = "Lazy", action = ":Lazy" },
          { icon = " ", key = "q", desc = "Quit", action = ":qa" },
        },
      },
      sections = {
        { section = "header" },
        { section = "keys", gap = 1, padding = 1 },
        {
          pane = 2,
          icon = string.rep("\n", 8) .. string.rep(" ", 20) .. " ",
          title = string.rep("\n", 8) .. "Projects\n",
          section = "projects",
          indent = 2,
          padding = 1,
        },
        {
          pane = 2,
          icon = string.rep(" ", 20) .. " ",
          title = "Recent Files\n",
          section = "recent_files",
          indent = 2,
          padding = 1,
        },
        {
          pane = 2,
          icon = string.rep(" ", 20) .. " ",
          title = "Git Status\n",
          section = "terminal",
          enabled = function()
            return Snacks.git.get_root() ~= nil
          end,
          cmd = "git status --short --branch --renames",
          height = 7,
          padding = 1,
          indent = 3,
          ttl = 5 * 60,
        },
        { section = "startup" },
      },
    },
  },
}
