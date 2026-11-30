#!/bin/bash
set -a
source .env
set +a

abc(){ echo $TEST; }

init_net(){
    if docker network inspect "$NETWORK" > /dev/null ; then
        echo ">>> $NETWORK exists"
    else
        docker network create $NETWORK;
        echo ">>> $NETWORK created"
    fi
}


init_net2(){
    docker network inspect "$NETWORK" > /dev/null 2>&1 && echo ">>> $NETWORK exists" || { docker network create "$NETWORK" > /dev/null 2>&1 && echo ">>> $NETWORK created"; }
}

db() {
    if [ "$(docker ps -q -f name=^$PG_CONTAINER$)" ]; then
        echo ">>> $PG_CONTAINER already running"
    else
        init_net
        if docker run \
            -d \
            --rm \
            --network "$NETWORK" \
            -p $POSTGRES_PORT:$POSTGRES_PORT \
            --env-file .env \
            -v "$PG_VOL":/var/lib/postgresql \
            --name "$PG_CONTAINER" \
            $PG_IMAGE > /dev/null 2>&1;
        then
            echo ">>> $PG_CONTAINER has started successfully"
        else
            echo ">>> $PG_CONTAINER failed to start"
            return 1
        fi
    fi

    echo -n "waiting for $PG_CONTAINER to be ready"
    until docker exec $PG_CONTAINER pg_isready -U $POSTGRES_USER -d $POSTGRES_DB > /dev/null;
    do
        echo -n "."; sleep 1
    done
        echo "... $PG_CONTAINER is ready"
}

cache(){
    if [ "$(docker ps -q -f name=^$REDIS_CONTAINER$)" ]; then
        echo ">>> $REDIS_CONTAINER already running"
    else
        init_net;
        docker run \
            -d \
            --rm \
            --network "$NETWORK" \
            -p $REDIS_PORT:$REDIS_PORT \
            --env-file .env \
            -v "$REDIS_VOL":/data \
            --name $REDIS_CONTAINER \
            $REDIS_IMAGE > /dev/null 2>&1;
        echo -n "waiting for $REDIS_CONTAINER to be ready"
        until docker exec $REDIS_CONTAINER redis-cli ping > /dev/null;
        do
            echo -n "."; sleep 1
        done
            echo "... $REDIS_CONTAINER is ready"
    fi
}

build(){
    docker build -t $FA_IMAGE --target dev .
}

api(){
    init_net;
    docker run \
        --rm \
        --env-file .env \
        --network $NETWORK \
        -p $FA_PORT:$FA_PORT \
        -v ${PWD}:/app \
        --name $FA_CONTAINER \
        $FA_IMAGE
}

all(){
    db;
    cache;
    api;
}


$@