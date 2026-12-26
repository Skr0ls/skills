import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import { base, groups, repo } from './src/catalog.mjs';

export default defineConfig({
  site: 'https://skr0ls.github.io',
  base,
  trailingSlash: 'always',
  publicDir: '../assets',
  vite: { server: { fs: { allow: ['.', '../assets'] } } },
  integrations: [
    starlight({
      title: 'Portable Skills',
      logo: { src: '../assets/icon.svg', alt: '' },
      favicon: '/icon.svg',
      social: [{ icon: 'github', label: 'GitHub', href: repo }],
      customCss: ['./src/theme.css'],
      sidebar: [
        { label: 'Start here', items: ['getting-started', 'workflows', 'organizing-agents', 'installation', 'updating'] },
        ...groups.map(({ label, skills }) => ({
          label, collapsed: true, items: skills.map(skill => 'catalog/' + skill.name),
        })),
      ],
    }),
  ],
});
