# env file by default
def_envfile="../.env"
envfile="${ENV_FILE:-$def_envfile}"

#!/usr/bin/env
. $envfile

docker run -it --rm \
    --shm-size=64gb \
    --name $CONTAINER_NAME \
    --detach-keys="ctrl-t" \
    -p $BACKEND_PORT:8888 \
    -p $UI_PORT:7860 \
    -v $PWD/../:/app/ \
    -v $SAVE_DIR:/output \
    -v $LOGS_DIR:/logs \
    -v $MODELS_DIR:/models \
    -w /app/ \
    -e HF_TOKEN=$HF_TOKEN \
    --user $UID_:$GID_ \
    --gpus "device=$GPU_ID" \
    $DOCKER_IMAGE \
        python3 -m imgen.server
