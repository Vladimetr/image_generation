# Run command:
# env ENV_FILE="./.my.env" sh start.sh

def_envfile="../.env"
envfile="${ENV_FILE:-$def_envfile}"

#!/usr/bin/env
. $envfile

# detach or interactive mode
arg=${1:-none}
if [ $arg = "-d" ]
then
    docker compose --env-file $envfile up -d
    echo URL: http://localhost:$WEBUI_PORT
else
    docker compose --env-file $envfile up
fi
