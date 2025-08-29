# Run command:
# env ENV_FILE="./.my.env" sh start.sh

def_envfile="../.env"
envfile="${ENV_FILE:-$def_envfile}"

#!/usr/bin/env
. $envfile

docker compose --env-file $envfile restart
