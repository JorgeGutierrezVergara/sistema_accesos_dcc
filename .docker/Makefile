# makefile

build:
	docker compose --file dc-produccion.yml --project-name apps-dcc-template up -d --build --force-recreate --remove-orphans
	docker ps

_build:
	docker compose down
	docker compose --project-name apps-dcc-template up -d --build --force-recreate --remove-orphans
	docker ps

update:
	git submodule update
	git stash
	git pull
	git stash pop

logs:
	docker logs -f apps-dcc-template

ssh:
	docker exec -it apps-dcc-template bash

__clean:
	docker stop apps-dcc-template
	docker rm apps-dcc-template
	docker stop postgresql
	docker rm postgresql
	rm -rf ./data
	make _build
	docker exec apps-dcc-template python manage.py migrate
	docker exec apps-dcc-template make loaddata
