# makefile

build:
	docker compose --file dc-produccion.yml --project-name control_acceso up -d --build --force-recreate --remove-orphans
	docker ps

_build:
	docker compose down
	docker compose --project-name control_acceso up -d --build --force-recreate --remove-orphans
	docker ps

update:
	git submodule update
	git stash
	git pull
	git stash pop

logs:
	docker logs -f control_acceso

ssh:
	docker exec -it control_acceso bash

__clean:
	docker stop control_acceso
	docker rm control_acceso
	docker stop postgresql
	docker rm postgresql
	rm -rf ./data
	make _build
	docker exec control_acceso python manage.py migrate
	docker exec control_acceso make loaddata
