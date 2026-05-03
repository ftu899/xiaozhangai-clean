<% if (defaultTheme) { %>---
# https://vitepress.dev/reference/default-theme-home-page
layout: home

hero:
  name: <%= title %>
  text: <%= description %>
  tagline: My great project tagline
  actions:
    - theme: brand
      text: Markdown Examples
      link: /markdown-examples
    - theme: alt
      text: API Examples
      link: /api-examples
---
layout: home
hero:
  name: "xiaozhangai.com"
  text: "AI Agent & 全栈开发"
  tagline: 从后端思维出发，探索 AI 时代的无限可能
  actions:
    - theme: brand
      text: 开始阅读
      link: /guide
---
features:
  - title: Feature A
    details: Lorem ipsum dolor sit amet, consectetur adipiscing elit
  - title: Feature B
    details: Lorem ipsum dolor sit amet, consectetur adipiscing elit
  - title: Feature C
    details: Lorem ipsum dolor sit amet, consectetur adipiscing elit
---
<% } else { %>---
home: true
---
<% } %>
