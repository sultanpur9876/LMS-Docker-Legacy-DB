build:
	docker compose -f local.yml up --build  --remove-orphans

up:
	docker compose -f local.yml up 

down:
	docker compose -f local.yml down

show-logs:
	docker compose -f local.yml logs

