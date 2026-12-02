(function () {
  "use strict";

  const CATEGORIES = ["全部", "大模型", "芯片算力", "AI 应用", "机器人", "安全治理", "其他"];
  const data = window.AI_NEWS_DATA || { updatedAt: "", items: [] };
  const state = {
    query: "",
    category: "全部",
    sort: "heat",
  };

  const els = {
    list: document.getElementById("newsList"),
    empty: document.getElementById("emptyState"),
    stats: document.getElementById("stats"),
    updatedAt: document.getElementById("updatedAt"),
    search: document.getElementById("searchInput"),
    sort: document.getElementById("sortSelect"),
    tabs: document.getElementById("categoryTabs"),
    template: document.getElementById("newsCardTemplate"),
  };

  function escapeHtml(value) {
    const div = document.createElement("div");
    div.textContent = value == null ? "" : String(value);
    return div.innerHTML;
  }

  function parseDate(value) {
    if (!value) return 0;
    const time = new Date(value).getTime();
    return Number.isFinite(time) ? time : 0;
  }

  function formatTime(value) {
    const time = parseDate(value);
    if (!time) return "时间未知";

    const now = Date.now();
    const diff = now - time;
    const minute = 60 * 1000;
    const hour = 60 * minute;
    const day = 24 * hour;

    if (diff < minute) return "刚刚";
    if (diff < hour) return `${Math.floor(diff / minute)} 分钟前`;
    if (diff < day) return `${Math.floor(diff / hour)} 小时前`;
    if (diff < 3 * day) return `${Math.floor(diff / day)} 天前`;

    return new Intl.DateTimeFormat("zh-CN", {
      month: "numeric",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    }).format(new Date(time));
  }

  function formatUpdate(value) {
    if (!value) return "等待首次更新";
    return new Intl.DateTimeFormat("zh-CN", {
      month: "long",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    }).format(new Date(value));
  }

  function normalizeCategory(category) {
    if (CATEGORIES.includes(category)) return category;
    return "其他";
  }

  function getTags(value) {
    if (Array.isArray(value)) return value.filter(Boolean);
    if (typeof value === "string" && value.trim()) return [value.trim()];
    return [];
  }

  function getFilteredItems() {
    const query = state.query.trim().toLowerCase();
    const items = data.items.filter((item) => {
      const matchCategory = state.category === "全部" || normalizeCategory(item.category) === state.category;
      if (!matchCategory) return false;

      if (!query) return true;
      const haystack = [
        item.title,
        item.summary,
        item.source,
        item.category,
        ...getTags(item.tags),
      ]
        .join(" ")
        .toLowerCase();
      return haystack.includes(query);
    });

    return [...items].sort((a, b) => {
      if (state.sort === "new") {
        return parseDate(b.publishedAt) - parseDate(a.publishedAt);
      }
      if (state.sort === "source") {
        return String(a.source).localeCompare(String(b.source), "zh-CN");
      }
      return (Number(b.heat) || 0) - (Number(a.heat) || 0);
    });
  }

  function renderTabs() {
    const counts = CATEGORIES.map((category) => {
      const count =
        category === "全部"
          ? data.items.length
          : data.items.filter((item) => normalizeCategory(item.category) === category).length;
      return { category, count };
    });

    els.tabs.innerHTML = counts
      .map(
        ({ category, count }) => `
          <button class="tab ${state.category === category ? "active" : ""}" data-category="${escapeHtml(category)}">
            ${escapeHtml(category)} <span>${count}</span>
          </button>
        `,
      )
      .join("");
  }

  function renderList() {
    const items = getFilteredItems();
    els.list.innerHTML = "";
    els.empty.hidden = items.length > 0;
    els.stats.textContent = `共 ${items.length} 条 · 按${
      state.sort === "heat" ? "综合热度" : state.sort === "new" ? "最新发布" : "来源"
    }排列`;

    const fragment = document.createDocumentFragment();
    items.forEach((item, index) => {
      const node = els.template.content.firstElementChild.cloneNode(true);
      const rank = index + 1;
      const heat = Math.max(0, Math.min(100, Number(item.heat) || 0));

      node.querySelector(".card__rank").textContent = String(rank).padStart(2, "0");
      node.querySelector(".source").textContent = item.source || "未知来源";
      node.querySelector(".time").textContent = formatTime(item.publishedAt);
      node.querySelector(".time").dateTime = item.publishedAt || "";

      const link = node.querySelector(".card__title a");
      link.textContent = item.title || "无标题";
      link.href = item.url || "#";

      node.querySelector(".card__summary").textContent = item.summary || "";

      const tagsEl = node.querySelector(".tags");
      tagsEl.innerHTML = getTags(item.tags)
        .slice(0, 3)
        .map((tag) => `<span class="tag">${escapeHtml(tag)}</span>`)
        .join("");

      const bar = node.querySelector(".heat__bar i");
      bar.style.width = `${heat}%`;
      node.querySelector(".heat__value").textContent = `${heat}°`;

      fragment.appendChild(node);
    });

    els.list.appendChild(fragment);
  }

  function render() {
    els.updatedAt.textContent = formatUpdate(data.updatedAt);
    renderTabs();
    renderList();
  }

  els.tabs.addEventListener("click", (event) => {
    const button = event.target.closest("[data-category]");
    if (!button) return;
    state.category = button.dataset.category;
    renderTabs();
    renderList();
  });

  els.search.addEventListener("input", (event) => {
    state.query = event.target.value;
    renderList();
  });

  els.sort.addEventListener("change", (event) => {
    state.sort = event.target.value;
    renderList();
  });

  render();
})();
