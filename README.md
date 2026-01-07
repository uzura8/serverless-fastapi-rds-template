# Pal Items

Constructed by

- ServerSide:
  - Python/FastAPI on Lambda + APIGateway
  - Deploy by Terraform and Serverless Framework

## Installation

### Preparation

Requirements:

- common
  - aws-cli >= 2.27.X
  - Terraform >= 1.14.X
- serverless
  - NodeJS >= 24.X
  - Python >= 3.14.X

#### Install Terraform

Install terraform on mac

```bash
brew install tfenv
tfenv install 1.14.3
tfenv use 1.14.3
```

#### Install Poetry

Install Poetry for python package management

```bash
curl -sSL https://install.python-poetry.org | python -
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
poetry --version
```

Install poetry-plugin-export plugin

```bash
poetry self add poetry-plugin-export
```

### Install Packages

Install npm packages

```bash
# At project root dir
cd (project_root/)backend
npm install
```

Setup venv and install python packages

```bash
# At project root dir
cd (project_root/)backend
poetry config --local virtualenvs.create true
poetry config --local virtualenvs.in-project true
poetry env use 3.13
poetry install --no-root --with dev
```

You need to install Poetry to manage python packages.
Refer to [Poetry Installation](https://python-poetry.org/docs/#installation) for more details.

## Deploy AWS Resources by Terraform

### Create AWS S3 Bucket for terraform state and frontend config

Create S3 Buckets like below in ap-northeast-1 region

- **your-serverless-deployment**
  - Store deployment state files by terraform and serverless framework
  - Create directory "terraform/your-project-name"
- **your-serverless-configs**
  - Store config files for app
  - Create directory "your-project-name/frontend/prd" and "your-project-name/frontend/dev"

#### 1. Edit Terraform config file

Copy sample file and edit variables for your env

```bash
cd (project_root_dir)/terraform
cp terraform.tfvars.sample terraform.tfvars
vi terraform.tfvars
```

#### 2. Edit remote setup script for EC2

Copy sample file and edit variables for your env

```bash
cd (project_root_dir)/terraform
cp bin/remote_setup_webapp.sh.sample bin/remote_setup_webapp.sh
vi bin/remote_setup_webapp.sh
```

#### 3. Prepare Lambda@Edge for Viewer Request

Copy sample file and edit variables for your env

```bash
cd (project_root_dir)/terraform
cp functions/src/viewer_request/configs/config.js.sample functions/src/viewer_request/configs/config.js
vi functions/src/viewer_request/configs/config.js
```

Execute below command to package Lambda@Edge function

```bash
sh bin/package_lambda_edge_function.sh
```

#### 4. Set AWS profile name to environment variable

```bash
export AWS_SDK_LOAD_CONFIG=1
export AWS_PROFILE=your-aws-profile-name
export AWS_REGION="ap-northeast-1"
```

#### 5. Execute terraform init

Command Example to init

```bash
terraform init -backend-config="bucket=your-deployment" -backend-config="key=terraform/your-project/terraform.tfstate" -backend-config="region=ap-northeast-1" -backend-config="profile=your-aws-profile-name"
```

#### 6. Execute terraform apply

```bash
terraform apply
```

### Setup ServerSide configs

Setup config files per stage

```bash
cd (project_root/)backend
cp -r config/stages-sample config/stages
vi config/stages/*
```

### Firebase setting

You need register and sign in to [Firebase](https://firebase.google.com/), before below settings

#### Create FIrebase Project

- Set project name
- Set to use GoogleAnalytics, if you need

#### Add web app

- Choose icon for "Add Web App"
- Input app-nickname and push "Register app" button
- After registered, push "Next" button
- And press "Continue to console" button, then you go back to the project top

#### Set frontend config

- Press "1 app" label, and press the cog icon of registered Web App
- Scroll to "Firebase SDK snippet" section, and select "config" radio button ![firebase_config_05](https://raw.githubusercontent.com/uzura8/expressbird/dev_gc/src/doc/assets/img/firebase_config_05.png)

Copy rows in "const firebaseConfig" object on the source code, and paste to

Edit `src/configs/firebase-app-sdk-config.json` referencing firebaseConfig object

```bash
cd (project_root_dir/)frontend
cp src/configs/firebase-app-sdk-config.json.sample src/configs/firebase-app-sdk-config.json
vi src/configs/firebase-app-sdk-config.json
```

#### Set ServerSide Config

Press "Service account" tab on "Settings" page, and press "Generate new private key" button

![firebase_config_06](https://raw.githubusercontent.com/uzura8/expressbird/dev_gc/src/doc/assets/img/firebase_config_06.jpg)

After downloaded, move the file to "src/server/config/" and rename "firebase-admin-credentials.json"

```bash
mv /path-to-downloaded-file backend/config/stages/firebase-admin-credentials.json
```

#### Authentication setting

- Open Authentication page.
- Register "Google Sign-in providers"

## Deploy Server Side Resources

### Create Domains for API

Execute below command

```bash
cd (project_root/)backend
export AWS_SDK_LOAD_CONFIG=1
export AWS_PROFILE="your-profile-name"
export AWS_REGION="ap-northeast-1"

npx sls create_domain --stage target-env
```

### Deploy to Lambda

Execute below command

```bash
cd (project_root/)backend
export AWS_SDK_LOAD_CONFIG=1
export AWS_PROFILE="your-profile-name"
export AWS_REGION="ap-northeast-1"

npx sls deploy --stage target-env --verbose
```

Migrate DB schema

```bash
# Update to latest revision
npx sls invoke -f migrate --stage dev --log --data '{"revision":"head"}'

# Upgrade by +1 revision
npx sls invoke -f migrate --stage dev --log --data '{"revision":"+1"}'
```

## Deploy Frontend Resources

### Set Environment Variables

- Access to <https://github.com/{your-account}/{repository-name}/settings/secrets/actions>
- Push "New repository secret"
- Add Below
  - **AWS_ACCESS_KEY_ID** : your-aws-access_key
  - **AWS_SECRET_ACCESS_KEY** : your-aws-secret_key
- Push "New repository variable"
- Add Below
  - For Production
    - **CLOUDFRONT_DISTRIBUTION** : your cloudfront distribution created by terraform for production
    - **S3_CONFIG_BUCKET**: "your-serverles-configs/your-project/frontend/prd" for production
    - **S3_RESOURCE_BUCKET**: "your-domain-static-site.example.com" for production
  - For Develop
    - **CLOUDFRONT_DISTRIBUTION_DEV** : your cloudfront distribution created by terraform for develop
    - **S3_CONFIG_BUCKET_DEV**: "your-serverles-configs/your-project/frontend/dev" for develop
    - **S3_RESOURCE_BUCKET_DEV**: "your-domain-static-site-dev.example.com" for develop

### Upload config file for frontend app

#### Edit config file

#### Basic config

```bash
cd (project_root_dir/)frontend
cp src/config/config.json.sample src/config/config.json
vi src/config/config.json
```

#### Upload S3 Bucket "your-serverless-configs/your-project-name/frontend/{stage}"

- config.json
- firebase-app-sdk-config.json

#### Deploy continually on pushed to git

## Project Layout

### For Backend

```bash
app/
├── api/                # API for server side
│   ├── items/          # Items API
│   └── categories/     # Categories API
├── cli/                # CLI commands
│   ├── utils/          # CLI utility functions
│   ├── main.py       # Main entry point for CLI commands
│   └── importer.py     # Importer CLI command
├── core/               # Core modules
│   ├── config/         # Configurations
│   ├── auth/           # Authentication
│   └── errors.py       # Error definitions
├── db/                 # DBインフラ層
│   ├── base.py         # Declarative Base Definition
│   ├── session.py      # Database connection
│   ├── migrations/     # Alembic マイグレーション (未実装)
│   └── seeds/          # 初期データシード
├── schemas/            # Pydantic schemas for data validation
├── models/             # Database models
├── repositories/       # Repositories for data access
├── services/           # ビジネスロジック／ユースケース層
│   └── importers/       # Importers for data processing
│       ├── planning_catalog_items/  # Importer for planning catalog items
│       └── mappers/     # Mappers for data transformation
├── utils/              # Utility functions
├── main.py             # Main entry point for the application
├── exceptions.py       # Custom exceptions
├── middlewares.py      # Middleware for request processing
├── routes.py           # Common processing for API routes
└── tests/              # Test cases
```

### For Frontend

```bash
src/
├── main.ts             # App entry point (createApp / mount / global plugins)
├── App.vue             # Root component
├── router/             # Vue Router definitions (routes, guards, scroll behavior)
├── views/              # Page components (route targets)
├── layouts/            # Layout components used by pages (e.g. default/admin layouts)
├── components/         # Reusable UI components (Atomic Design)
│   ├── atoms/          # Smallest UI parts (Button, Input, Icon, etc.)
│   ├── molecules/      # Composed small components (FormRow, SearchBox, etc.)
│   └── organisms/      # Larger UI blocks (Header, Sidebar, complex forms, etc.)
├── composables/        # Reusable Composition API logic (useXXX)
├── stores/             # Pinia stores (state management)
├── apis/               # API clients / endpoints wrappers (Axios, typed requests)
├── types/              # TypeScript types and interfaces (DTO, domain types)
├── configs/            # App configuration (env mapping, constants, feature flags)
├── i18n/               # vue-i18n resources (messages, locale setup)
├── assets/             # Static assets imported from code (images, styles, etc.)
├── utils/              # Generic helpers (formatters, validators, small utilities)
├── lib/                # Third-party wrappers / infrastructure modules (adapters)
├── eventBus.ts         # Global event bus (cross-component events)
└── fontawesome.ts      # FontAwesome setup (icon registration)
```

## DB Backup by MySQL Dump on Lambda

Prepare

```bash
cd (project_root/)backend
. .venv/bin/activate
```

Edit config file

```bash
vi config/stages/Target-stage.yml
# Edit item for dbBackup
```

```bash
cd (project_root/)backend/
cd db-backup/ # It's important to run this command in the db-backup directory
```

```bash
npx sls deploy --stage Target-stage --verbose
```

## Development

### Local Development

Install packages for development (if you haven't done yet)

```bash
cd (project_root/)backend
poetry install --only dev
```

### Work on local

#### Prepare Local Environment

```bash
cd (project_root/)backend
cp develop/env.sh.sample develop/env.sh
vi develop/env.sh
# Edit variables for your local environment
```

Apply environment variables

```bash
source develop/env.sh
```

#### DB Setup

##### Start Local MySQL (Docker)

```bash
cd (project_root/)backend
sh develop/docker_mysql_run.sh
```

##### Create Local DB

```bash
echo "CREATE DATABASE your_db_name DEFAULT CHARACTER SET utf8mb4 DEFAULT COLLATE utf8mb4_0900_ai_ci" | mysql -u your_username -p -P3306 -h 127.0.0.1
```

##### Execute CLI commands (Schema = Alembic, Seed = separate)

```bash
cd (project_root/)backend

# Help
poetry run pal-items-cli --help
poetry run pal-items-cli db --help

# --- Schema operations (Alembic) ---
poetry run pal-items-cli db upgrade        # (= alembic upgrade head)
poetry run pal-items-cli db current        # show current revision
poetry run pal-items-cli db heads          # show heads (detect branching)
poetry run pal-items-cli db history        # show revision history

# --- Data operations (Seed) ---
poetry run pal-items-cli db seed-db        # insert initial data (seed only)
poetry run pal-items-cli db seed-db --upgrade  # upgrade head first, then seed

# --- Rebuild (dev only) ---
poetry run pal-items-cli db drop-db        # drop all tables (reflect DB)
poetry run pal-items-cli db refresh-db     # drop -> upgrade head -> seed
```

#### Import Items from CSV

```bash
cd (project_root/)backend
poetry run pal-items-cli import planning-catalog-items path/to/your/file.csv --chunk-size=50
poetry run pal-items-cli import webcata-items path/to/your/file.tsv --chunk-size=50
```

#### WEB App on local

Build Docker container and start

```bash
cd (project_root/)backend
poetry run uvicorn app.main:app --reload
```

Request [http://127.0.0.1:8000](http://127.0.0.1:8000)
API document is available at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

#### Generate Typescript Types

```bash
cd (project_root/)frontend
npm run gen:api-types
```

#### Execute Script

```bash
cd (project_root/)backend
npx sls invoke local --function funcName --data param
```

### DB Migration

#### Initialize Alembic

Execute below command **only one time** to initialize alembic

```bash
cd (project_root/)backend
poetry run alembic init migrations
```

#### Create Migration Script

```bash
poetry run alembic revision --autogenerate -m "your-migration-message"
```

#### Apply Migration

```bash
poetry run alembic upgrade head
```

**Other way: Project CLI (Typer)**

```bash
poetry run python -m app.cli.main db upgrade head
```

#### Check Migration Status (Optional)

Show current revision (DB state)

```bash
cd (project_root/)backend
poetry run python -m app.cli.main db current
```

Show heads (latest revision in code)

```bash
poetry run python -m app.cli.main db heads
```

Show history (revision chain)

```bash
poetry run python -m app.cli.main db history
```

### Test

```bash
cd (project_root/)backend
poetry run pytest
```

## Destroy Resources

If you deployed dbBackup function, execute below command

```bash
export AWS_SDK_LOAD_CONFIG=1
export AWS_PROFILE="your-profile-name"
export AWS_REGION="ap-northeast-1"

cd (project_root/)backend/
cd db-backup/ # It's important to run this command in the db-backup directory
npx sls remove --stage Target-stage --verbose
```

Destroy for serverless resources

```bash
export AWS_SDK_LOAD_CONFIG=1
export AWS_PROFILE="your-profile-name"
export AWS_REGION="ap-northeast-1"

cd (project_root/)backend
npx sls remove --stage Target-stage --verbose
npx sls delete_domain --stage Target-stage
```

Removed files in S3 Buckets named "your-domain.example.com-cloudfront-logs" and "your-domain.example.com"

Destroy for static server resources by Terraform

```bash
cd (project_root/)terraform
terraform destroy
```
