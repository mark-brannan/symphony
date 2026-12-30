# The plugin test rig's images. scripts/plugin_rig.py assembles the build
# context (nothing here is built from the checkout directly) and picks targets.
ARG SERVER_IMAGE=signalk/signalk-server:latest

FROM ${SERVER_IMAGE} AS base
USER root
RUN install -d -o node -g node /opt/rig /tmp/pack
USER node
WORKDIR /opt/rig
COPY --chown=node:node package.json ./

# --- the plugin set, pinned: `lockfile` is exported to the rig's cache -------
FROM base AS lock
RUN npm install --package-lock-only --package-lock=true --no-audit --no-fund

FROM scratch AS lockfile
COPY --from=lock /opt/rig/package-lock.json /

# --- layer 1: Symphony's plugins. Slow; rebuilt only when the lockfile changes
FROM base AS plugins
COPY --chown=node:node package-lock.json ./
RUN --mount=type=cache,target=/home/node/.npm,uid=1000,gid=1000 \
    npm ci --package-lock=true --no-audit --no-fund

# --- layer 2: the plugin under test, packed as npm would publish it ----------
FROM base AS pack
COPY --chown=node:node plugin/ /tmp/pack/src/
RUN --mount=type=cache,target=/home/node/.npm,uid=1000,gid=1000 \
    cd /tmp/pack/src \
    && if [ -f package-lock.json ]; then npm ci --no-audit --no-fund; else npm install --no-audit --no-fund; fi \
    && npm run build --if-present \
    && npm pack --pack-destination /tmp/pack

FROM plugins AS plugins-pr
COPY --from=pack --chown=node:node /tmp/pack/*.tgz /tmp/pack/pr.tgz
RUN --mount=type=cache,target=/home/node/.npm,uid=1000,gid=1000 \
    npm install --package-lock=true --no-audit --no-fund /tmp/pack/pr.tgz

# --- layer 3: Symphony's config, minus secrets, plus the overlay. The compose
# file mounts a fresh volume here, which docker fills from the image. The
# plugins stay outside it, so a run does not copy node_modules.
FROM plugins AS released
COPY --chown=node:node probe.js /opt/rig/
COPY --chown=node:node seed/ /home/node/.signalk/
RUN ln -s /opt/rig/node_modules /home/node/.signalk/node_modules

FROM plugins-pr AS pr
COPY --chown=node:node probe.js /opt/rig/
COPY --chown=node:node seed/ /home/node/.signalk/
RUN ln -s /opt/rig/node_modules /home/node/.signalk/node_modules

# --- the CAN side: owns the network namespace and can0, and plays the traffic
FROM alpine:3.20 AS can
RUN apk add --no-cache iproute2 can-utils
COPY boat.log /boat.log
