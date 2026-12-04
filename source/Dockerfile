FROM node:22-alpine AS build
WORKDIR /app
COPY package.json pnpm-lock.yaml pnpm-workspace.yaml ./
RUN npx --yes --package=pnpm@11.25.0 pnpm install --frozen-lockfile
COPY . .
RUN npx --yes --package=pnpm@11.25.0 pnpm build

FROM node:22-alpine AS runtime
WORKDIR /app
ENV NODE_ENV=production
ENV PORT=3000
COPY --from=build /app/dist ./dist
COPY server.mjs ./server.mjs
COPY map-config.mjs ./map-config.mjs
EXPOSE 3000
CMD ["node", "server.mjs"]
