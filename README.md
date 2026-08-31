# NetBox Custom Objects Docker Mod

This local Docker Mod queues the LinuxServer.io NetBox plugin distribution
`netboxlabs-netbox-custom-objects==0.6.1` for installation when it is not
already present.

## Compatibility

Plugin version 0.6.1 supports NetBox 4.5.2 through 4.7.x and requires Python
3.10 or newer. It is compatible with the LinuxServer.io NetBox image running
NetBox Community v4.6.5.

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
configuration.

## Rollback

1. Remove `netbox_custom_objects` from the `PLUGINS` list in
   `configuration.py`.
2. Restart/recreate NetBox and verify that it starts and remains healthy.
3. Remove the mod image reference from `DOCKER_MODS` if it is no longer
   needed, then restart/recreate NetBox again.
