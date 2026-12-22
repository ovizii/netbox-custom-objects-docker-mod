# NetBox Custom Objects Docker Mod

This local Docker Mod queues the LinuxServer.io NetBox plugin distribution
`netboxlabs-netbox-custom-objects==0.6.1` for installation when it is not
already present.

## Compatibility

The deployment target is recorded in `compatibility-target.json` (NetBox
4.7.0, Python 3.12.14). Before a pull request can be published, CI checks the
pinned plugin version against the upstream
[`COMPATIBILITY.md`](https://github.com/netboxlabs/netbox-custom-objects/blob/main/COMPATIBILITY.md)
matrix. Missing or ambiguous matrix entries and incompatible targets fail
closed.

Renovate uses its standard regex custom manager and PyPI datasource to track
the exact plugin pin in the mod startup script. Updates are proposed as
non-automerge pull requests; the compatibility check runs before the existing
tag/manual build-and-publish workflow can publish an image.

## Build

From this directory:

```sh
docker build -t <registry>/<namespace>/netbox-custom-objects-docker-mod:0.6.1 .
```

Registry image reference:
`ghcr.io/ovizii/netbox-custom-objects-docker-mod:0.6.1`

Use it through the LinuxServer.io container's `DOCKER_MODS` setting:

```text
DOCKER_MODS=ghcr.io/ovizii/netbox-custom-objects-docker-mod:0.6.1
```

This repository intentionally does not modify production Compose or container
configuration. Updating the published mod does not change any deployed
`DOCKER_MODS` reference; production adoption is a separate reviewed change.

## Rollback

1. Remove `netbox_custom_objects` from the `PLUGINS` list in
   `configuration.py`.
2. Restart/recreate NetBox and verify that it starts and remains healthy.
3. Remove the mod image reference from `DOCKER_MODS` if it is no longer
   needed, then restart/recreate NetBox again.
