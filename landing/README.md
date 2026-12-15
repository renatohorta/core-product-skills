# Landing page (coreproduct.io)

Site da Core Product, em TanStack Start + React + Tailwind v4, importado do projeto
"Core Product Community" do Lovable.

```sh
npm install
npm run dev     # servidor local
npm run build   # build de produção
npm test        # vitest
```

Notas:

- O `bun.lock` do Lovable não foi copiado. `npm install` gera um `package-lock.json`.
- O build usa `@lovable.dev/vite-tanstack-config`, que escolhe o alvo Cloudflare por padrão.
  O deploy atual em `site/` (S3 + CloudFront) é estático e independente desta pasta.
- `src/routeTree.gen.ts` é gerado pelo TanStack Router.
- `site/` continua sendo a landing publicada até esta ser publicada no lugar dela.
