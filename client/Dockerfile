# Faza 1: sklapanje React sajta (npm run build pravi folder dist/)
FROM node:22-alpine AS build

WORKDIR /app

# Prvo samo spisak paketa, da Docker kešira instalaciju
COPY package.json package-lock.json ./
RUN npm ci

COPY . .

# Vite adresu engine-a "ugrađuje" u sajt pri sklapanju, pa se prosleđuje ovde
ARG VITE_API_URL=http://localhost:5000
ENV VITE_API_URL=$VITE_API_URL
RUN npm run build

# Faza 2: samo gotovi fajlovi i nginx (mala slika, bez Node-a)
FROM nginx:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
