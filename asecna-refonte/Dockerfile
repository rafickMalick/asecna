# Étape 1 : construit le site (photos manquantes téléchargées, images en WebP, polices allégées)
FROM python:3.12-slim AS build
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
# ne télécharge que ce qui manque dans assets/photos, puis lance build.py
RUN python outils/telecharger_photos.py

# Étape 2 : sert le résultat avec nginx (pas de Python dans l'image finale)
FROM nginx:1.27-alpine
COPY docker/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist/web/ /usr/share/nginx/html/
# la version fichier unique reste téléchargeable pour une consultation hors ligne
COPY --from=build /app/dist/index.html /usr/share/nginx/html/hors-ligne.html
EXPOSE 80
