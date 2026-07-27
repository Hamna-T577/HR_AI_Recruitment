# Use Node.js 20
FROM node:20-bookworm

# Create app directory
WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm install

# Copy the React project
COPY . .

# Expose Vite port
EXPOSE 3000

# Start Vite
CMD ["npm", "run", "dev", "--", "--host"]