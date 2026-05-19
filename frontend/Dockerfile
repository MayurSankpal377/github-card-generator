FROM nginx:alpine

# Copy the frontend file to a template location
COPY index.html /usr/share/nginx/html/index.html.template

# Use a custom entrypoint to perform environment variable substitution
# This replaces ${BACKEND_URL} in the index.html at runtime
CMD ["/bin/sh", "-c", "envsubst '${BACKEND_URL}' < /usr/share/nginx/html/index.html.template > /usr/share/nginx/html/index.html && exec nginx -g 'daemon off;'"]
