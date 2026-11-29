# syntax=docker/dockerfile:1
# Static website built from https://github.com/jaykumsi/enterprise-appliance
# ADD with a git URL re-checks the branch on every build, so `docker compose build`
# picks up new commits automatically.
ARG SITE_REPO=https://github.com/jaykumsi/enterprise-appliance.git
ARG SITE_REF=main

FROM nginx:1.27-alpine
ARG SITE_REPO
ARG SITE_REF
ADD ${SITE_REPO}#${SITE_REF} /usr/share/nginx/html
# Build tooling, the large LFS question bank and this Docker setup are not used by the website.
RUN rm -rf /usr/share/nginx/html/enterprise-appliance-docker && rm -f /usr/share/nginx/html/build_site.py \
          /usr/share/nginx/html/.gitattributes /usr/share/nginx/html/.gitignore \
          /usr/share/nginx/html/domains/SQL/Excerises/domain_interview_questions.jsonl
# Control Tower actions: add the script and styles to every company's control-tower.html.
COPY control-tower/ /usr/share/nginx/html/assets/
RUN for f in /usr/share/nginx/html/domains/*/control-tower.html; do \
      sed -i -e 's#</head>#<link rel="stylesheet" href="../../assets/control-tower-actions.css"><script src="../../assets/control-tower-actions.js" defer></script></head>#' \
             -e 's#Control Tower</title>#AWS Control Tower</title>#' "$f"; \
    done && \
    for f in /usr/share/nginx/html/domains/*/*.html; do \
      sed -i 's#<span class="label">Control Tower</span>#<span class="label">AWS Control Tower</span>#' "$f"; \
    done
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
HEALTHCHECK --interval=30s --timeout=5s --retries=3 CMD wget -q -O /dev/null http://127.0.0.1/ || exit 1
