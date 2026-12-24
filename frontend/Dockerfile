FROM node:22.19.0-slim
WORKDIR /srv
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN chown -R node:node /srv
USER node
CMD ["npm", "run", "dev"]

