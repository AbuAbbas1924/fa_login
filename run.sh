#!/bin/bash

NETWORK=login-net
# Container Name
PG_CONT=login_pg
PG_VOL=login_pg_vol
FA_BUILD=login_build
FA_CONT=login_server

init_net(){
    if docker network inspect "$NETWORK" > /dev/null ; then
        echo ">>> $NETWORK exists"
    else
        docker network create $NETWORK;
        echo ">>> $NETWORK created"
    fi
}


init_net2(){
    docker network insepct "$NETWORK" > /dev/null 2>&1 || docker network create $NETWORK
}

start_db(){
    init_net;
    docker run \
    -d \
    --rm \
    --network $NETWORK \
    -p 5432:5432 \
    --env-file .env \
    -v $PG_VOL:/var/lib/postgresql \
    --name $PG_CONT \
    postgres:19rc1-alpine
}

db() {
    if [ "$(docker ps -q -f name=^$PG_CONT$)" ]; then
        echo ">>> $PG_CONT  already running"
    elif start_db > /dev/null; then
        echo ">>> $PG_CONT has started successfully"
    else
        echo ">>> $PG_CONT failed to start, there is a problem with start_db"
    fi
}

build(){
    docker build -t $FA_BUILD --target dev .
}

run(){
    init_net;
    docker run \
        --rm \
        --env-file .env \
        --network $NETWORK \
        -p 8000:8000 \
        -v ${PWD}:/app \
        --name $FA_CONT \
        $FA_BUILD
}

$@