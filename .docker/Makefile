# makefile

build:
	docker compose --file dc-produccion.yml --project-name control_accesos up -d --build --force-recreate --remove-orphans
	docker ps

_build:
	docker compose down
	docker compose --project-name control_accesos up -d --build --force-recreate --remove-orphans
	docker ps

update:
	git submodule update
	git stash
	git pull
	git stash pop

logs:
	docker logs -f control_accesos

ssh:
	docker exec -it control_accesos bash

__clean:
	docker stop control_accesos
	docker rm control_accesos
	docker stop postgresql
	docker rm postgresql
	rm -rf ./data
	make _build
	docker exec control_accesos python manage.py migrate
	docker exec control_accesos make loaddata
