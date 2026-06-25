FROM node:22-alpine

WORKDIR /app

COPY frontend/datagator/package*.json ./

RUN npm install

COPY frontend/datagator/ .

EXPOSE 5173

CMD ["npm", "run", "dev", "--", "--host"]