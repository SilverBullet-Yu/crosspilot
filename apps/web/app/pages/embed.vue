<script setup lang="ts">
useHead({ title: "知乎小分栏原型 · CrossPilot 2.0" })
</script>

<template>
  <main class="embed-preview">
    <section class="embed-card" aria-labelledby="embed-title">
      <div class="embed-brand">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <circle cx="12" cy="12" r="9.5" />
          <path d="m15.9 8.1-2.3 5.5-5.5 2.3 2.3-5.5Z" />
        </svg>
        CrossPilot
      </div>
      <h1 id="embed-title">这个出海卖点，<br>消费者买账吗？</h1>
      <p>带上一条知乎观点，找出下一步该验证的问题。当前预览不提供真实消费者评论。</p>
      <NuxtLink class="embed-action" to="/zhihu">开始验证观点</NuxtLink>
      <p class="embed-note">可嵌入原型 · 尚未接入知乎官方板块</p>
    </section>
  </main>
</template>

<style scoped>
.embed-preview {
  --embed-accent: light-dark(#087f7b, #dafa9c);
  min-height: 100vh;
  padding: 16px 14px;
  background: var(--panel);
  color: light-dark(#202731, var(--ink));
  overflow-wrap: anywhere;
}
.embed-card { width: min(380px, 100%); margin-inline: auto; padding: 24px; border: 1px solid light-dark(#e5e8ed, var(--line)); border-radius: 12px; }
.embed-brand { display: flex; align-items: center; gap: 8px; height: 30px; margin-bottom: 16px; color: var(--embed-accent); font-weight: 750; }
.embed-brand svg { flex: none; width: 23px; height: 23px; fill: none; stroke: currentColor; stroke-width: 1.7; stroke-linejoin: round; }
.embed-card h1 { margin: 0; font-size: 24px; line-height: 1.5; letter-spacing: -.025em; }
.embed-card p { margin: 12px 0 0; color: light-dark(#586b7c, var(--ink-faint)); line-height: 1.9; }
.embed-action { display: flex; align-items: center; justify-content: center; width: 100%; min-height: 43px; margin-top: 24px; padding: 9px 13px; border: 1px solid var(--embed-accent); border-radius: 7px; background: var(--embed-accent); color: var(--accent-ink); font-size: 13px; font-weight: 700; line-height: 1.4; text-align: center; text-decoration: none; }
.embed-action:hover { filter: brightness(.92); }
.embed-action:focus-visible { outline-color: var(--embed-accent); outline-offset: 3px; }
.embed-card .embed-note { margin-top: 14px; font-size: 12px; text-align: center; }
</style>
