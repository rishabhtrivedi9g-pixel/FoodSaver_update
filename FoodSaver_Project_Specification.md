# FoodSaver

## Project Requirements, Architecture & Development Specification

**Project type:** AI/ML + Backend Engineering\
**Initial environment:** One college hostel mess\
**Initial deployment scope:** Single organization\
**Primary objective:** Predict meal-level food surplus and coordinate
safe, measurable redistribution.

**Document status:** Initial project specification (v1.0)\
**Implementation status:** Planning and backend foundation stage

------------------------------------------------------------------------

# 1. Executive Summary

FoodSaver is a hostel food-surplus prediction and redistribution system.
It helps a college hostel mess record food preparation and consumption,
estimate leftover quantities, identify potential surplus, and track
redistribution to approved recipients.

The first release focuses on one hostel mess. It is intentionally
backend-first, with a minimal dashboard or API interface. The system
will collect real operational data and use it to build and evaluate a
machine-learning model.

FoodSaver is not merely a food-waste prediction model. Its intended
workflow connects prediction to an operational action: identifying
surplus early enough for a responsible person to assess it and arrange
redistribution.

## 1.1 Core product principle

**Prediction and food-safety verification are separate
responsibilities.**

The ML model estimates leftover quantity. It does not determine whether
food is safe to consume. Safety eligibility must be confirmed by an
authorized human using appropriate food-handling procedures, time and
temperature records, and applicable local requirements.

------------------------------------------------------------------------

# 2. Problem Statement

College hostel messes prepare food using expected attendance, past
experience, and estimates of student consumption. Actual attendance and
consumption vary from day to day due to holidays, exams, events, menu
preferences, and other factors.

This creates several problems:

1.  Food may be prepared in excess of actual demand.
2.  Leftover quantities are often not recorded consistently.
3.  Mess administrators may not have reliable historical data to improve
    preparation planning.
4.  Potentially usable surplus may not be identified early enough for
    redistribution.
5.  There may be no structured record of how much surplus was offered,
    collected, delivered, or discarded.
6.  The hostel may lack measurable evidence of food-waste reduction.

## 2.1 Proposed solution

FoodSaver will provide a centralized workflow to:

-   Record meal sessions and expected attendance.
-   Maintain a catalogue of food items.
-   Record prepared quantities for each meal item.
-   Predict likely leftover quantities using historical data.
-   Record actual attendance and actual leftovers after a meal.
-   Identify potential surplus for human review.
-   Record safety verification separately from ML predictions.
-   Track collection and delivery of approved surplus.
-   Generate reports on preparation, leftovers, redistribution, and
    estimated waste avoided.

## 2.2 Initial users

  -----------------------------------------------------------------------
  User                                Responsibilities
  ----------------------------------- -----------------------------------
  Mess administrator                  Creates meal records, records
                                      attendance and food quantities

  Hostel manager                      Reviews reports and food-waste
                                      trends

  Distribution coordinator            Reviews eligible surplus and
                                      records collection/delivery

  System administrator                Manages staff accounts and access
  -----------------------------------------------------------------------

For the MVP, these roles can be simplified. The initial implementation
should avoid an elaborate permission system until the core workflow
works.

------------------------------------------------------------------------

# 3. Scope

## 3.1 MVP features

1.  Staff authentication and role-based access.
2.  Food-item catalogue.
3.  Meal-session creation.
4.  Expected attendance recording.
5.  Food preparation quantity recording.
6.  Actual attendance and leftover recording.
7.  Baseline surplus prediction.
8.  Prediction history and model-version tracking.
9.  Surplus listing creation.
10. Human food-safety verification.
11. Redistribution collection and delivery records.
12. Basic daily and weekly analytics.

## 3.2 Out of scope for the first release

-   Multiple hostel or campus support.
-   Automatic integration with college attendance systems.
-   Automatic weighing or computer-vision estimation.
-   Automated food-safety certification.
-   Complex NGO discovery and route optimization.
-   WhatsApp/SMS notification integrations.
-   Native mobile application.
-   Deep-learning models.
-   Microservices architecture.

These may be considered after the single-hostel workflow is validated.

## 3.3 Assumptions and constraints

-   The first deployment serves one hostel mess.
-   Staff enter operational data manually.
-   Solid-food quantities are stored in kilograms in the MVP.
-   The system records actual leftovers after each meal.
-   Predictions are estimates, not guarantees.
-   Food safety is a human-verified process.
-   Redistribution is recorded only when a real handover occurs.
-   Synthetic data may be used for development tests but must never be
    represented as real hostel data or used to claim real-world model
    performance.

------------------------------------------------------------------------

# 4. User Workflow

## 4.1 Before a meal

1.  An authorized staff member creates a meal session.
2.  They select the date and meal type: breakfast, lunch, or dinner.
3.  They enter expected attendance.
4.  They add food items and planned/prepared quantities.
5.  FoodSaver generates a prediction using information available at that
    time.
6.  The administrator reviews the prediction as decision support.

## 4.2 After a meal

1.  Staff enter actual attendance.
2.  Staff record actual leftover quantity for each food item.
3.  FoodSaver stores actual values separately from predictions.
4.  The system calculates basic consumption and surplus statistics.
5.  Potential surplus can be submitted for human verification.

## 4.3 Redistribution

1.  A surplus listing is created for a meal item.
2.  The responsible person checks food type, preparation time, handling
    history, and applicable safety requirements.
3.  The listing becomes available only after authorized verification.
4.  A recipient is selected.
5.  Collection and delivery quantities and timestamps are recorded.
6.  The listing is completed, partially fulfilled, cancelled, or expired
    as appropriate.

------------------------------------------------------------------------

# 5. Functional Requirements

  -----------------------------------------------------------------------
  ID                      Requirement             Priority
  ----------------------- ----------------------- -----------------------
  FR-01                   Authorized staff can    Must
                          log in                  

  FR-02                   Staff can create and    Must
                          view food items         

  FR-03                   Staff can create meal   Must
                          sessions                

  FR-04                   Staff can record        Must
                          expected attendance     

  FR-05                   Staff can add food      Must
                          items and prepared      
                          quantities to a meal    

  FR-06                   Staff can record actual Must
                          attendance              

  FR-07                   Staff can record actual Must
                          leftovers               

  FR-08                   System can generate and Must
                          store predictions       

  FR-09                   System can create       Must
                          surplus listings        

  FR-10                   Authorized staff can    Must
                          verify safety           
                          eligibility             

  FR-11                   System can record       Must
                          collection and delivery 

  FR-12                   System can show daily   Should
                          and weekly analytics    

  FR-13                   System can compare      Should
                          prediction against      
                          actual leftovers        

  FR-14                   System can export       Should
                          records for model       
                          training                

  FR-15                   System can notify       Later
                          recipients              
  -----------------------------------------------------------------------

## 5.1 Non-functional requirements

-   Validate all incoming quantities and dates.
-   Use decimal database types for measured quantities.
-   Store timestamps consistently, preferably in UTC, and display them
    in the hostel's local timezone.
-   Protect passwords using a secure password-hashing algorithm.
-   Restrict endpoints by user role.
-   Keep an audit trail for safety verification and redistribution
    status changes.
-   Avoid duplicate meal-item records for the same food item in one meal
    unless explicitly supported.
-   Use database transactions for operations that update related
    quantities or statuses.
-   Keep model training separate from normal API request handling.
-   Log prediction model version and prediction timestamp.
-   Test important business rules with automated tests.

------------------------------------------------------------------------

# 6. System Architecture

## 6.1 Architecture style

Use a **modular monolith** for the first release.

A single FastAPI application will contain separate modules for
authentication, food catalogue, meals, prediction, surplus,
redistribution, and analytics. This is simpler to develop, test, deploy,
and debug than microservices for a single-hostel project.

## 6.2 High-level architecture

``` text
Mess Administrator / Hostel Manager / Coordinator
                         |
                         v
                    REST API
                      FastAPI
                         |
                         v
                 Application Services
       +-----------------+------------------+
       |                 |                  |
       v                 v                  v
   Meal Service    Prediction Service   Redistribution
       |                 |               Service
       |                 v                  |
       |             Saved ML Model          |
       |                                    |
       +----------------+-------------------+
                        |
                        v
                  SQLAlchemy ORM
                        |
                        v
                     MySQL
                        |
                        v
                 Analytics / Reports
```

## 6.3 Technology stack

  Layer                  Technology                Purpose
  ---------------------- ------------------------- ----------------------------------
  Programming language   Python                    Backend and ML
  API framework          FastAPI                   REST API
  Database               MySQL                     Persistent storage
  ORM                    SQLAlchemy                Database models and queries
  Validation             Pydantic                  Request/response validation
  Data analysis          Pandas, NumPy             Cleaning and analysis
  ML baseline            Scikit-learn              Regression models and evaluation
  Later ML candidate     XGBoost                   Tabular regression comparison
  Testing                Pytest, HTTPX             Unit and API tests
  API docs               Swagger/OpenAPI           Interactive API documentation
  Version control        Git/GitHub                Source control
  Containerization       Docker                    Reproducible deployment
  Frontend               Minimal dashboard later   Staff interface

Do not add technologies just to make the stack look larger. Every
dependency should solve a real project requirement.

------------------------------------------------------------------------

# 7. Database Design

## 7.1 Main entities

1.  `users`
2.  `food_items`
3.  `meal_sessions`
4.  `meal_items`
5.  `recipient_partners`
6.  `surplus_listings`
7.  `redistribution_records`
8.  `prediction_records`
9.  `audit_logs` (recommended for traceability)

## 7.2 Entity relationships

``` text
USERS 1 -------- N MEAL_SESSIONS
MEAL_SESSIONS 1 - N MEAL_ITEMS
FOOD_ITEMS 1 ---- N MEAL_ITEMS

MEAL_ITEMS 1 ---- N PREDICTION_RECORDS

MEAL_ITEMS 1 ---- 0..N SURPLUS_LISTINGS
SURPLUS_LISTINGS 1 ---- N REDISTRIBUTION_RECORDS
RECIPIENT_PARTNERS 1 -- N REDISTRIBUTION_RECORDS

USERS 1 -------- N AUDIT_LOGS
```

A meal session represents one service event, such as lunch on a
particular date. A meal item represents one food item served during that
event. The `meal_items` table resolves the many-to-many relationship
between meal sessions and food items.

## 7.3 SQL schema (initial logical design)

The following is a starting MySQL schema. It should be implemented and
tested incrementally. Exact column sizes, indexes, foreign-key behavior,
and migrations may be refined during implementation.

``` sql
CREATE DATABASE foodsaver;
USE foodsaver;

CREATE TABLE users (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(120) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM(
        'ADMIN',
        'MESS_STAFF',
        'MANAGER',
        'COORDINATOR'
    ) NOT NULL DEFAULT 'MESS_STAFF',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE food_items (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(120) NOT NULL UNIQUE,
    category VARCHAR(80),
    unit VARCHAR(20) NOT NULL DEFAULT 'kg',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE meal_sessions (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    meal_date DATE NOT NULL,
    meal_type ENUM('BREAKFAST', 'LUNCH', 'DINNER') NOT NULL,
    expected_attendance INT NOT NULL,
    actual_attendance INT NULL,
    special_event BOOLEAN NOT NULL DEFAULT FALSE,
    notes TEXT,
    created_by BIGINT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_meal_creator
        FOREIGN KEY (created_by) REFERENCES users(id),
    CONSTRAINT chk_expected_attendance
        CHECK (expected_attendance >= 0),
    CONSTRAINT chk_actual_attendance
        CHECK (actual_attendance IS NULL OR actual_attendance >= 0),
    UNIQUE KEY uq_meal_date_type (meal_date, meal_type)
);

CREATE TABLE meal_items (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    meal_session_id BIGINT NOT NULL,
    food_item_id BIGINT NOT NULL,
    prepared_quantity_kg DECIMAL(10,3) NOT NULL,
    actual_leftover_kg DECIMAL(10,3) NULL,
    recorded_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_meal_item_session
        FOREIGN KEY (meal_session_id)
        REFERENCES meal_sessions(id),
    CONSTRAINT fk_meal_item_food
        FOREIGN KEY (food_item_id)
        REFERENCES food_items(id),
    CONSTRAINT chk_prepared_quantity
        CHECK (prepared_quantity_kg >= 0),
    CONSTRAINT chk_actual_leftover
        CHECK (
            actual_leftover_kg IS NULL
            OR actual_leftover_kg >= 0
        ),
    UNIQUE KEY uq_session_food (meal_session_id, food_item_id)
);

CREATE TABLE prediction_records (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    meal_item_id BIGINT NOT NULL,
    predicted_leftover_kg DECIMAL(10,3) NOT NULL,
    model_name VARCHAR(100) NOT NULL,
    model_version VARCHAR(50) NOT NULL,
    prediction_created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_prediction_meal_item
        FOREIGN KEY (meal_item_id) REFERENCES meal_items(id),
    CONSTRAINT chk_predicted_leftover
        CHECK (predicted_leftover_kg >= 0)
);

CREATE TABLE recipient_partners (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(180) NOT NULL,
    contact_name VARCHAR(120),
    phone VARCHAR(30),
    email VARCHAR(255),
    address TEXT,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE surplus_listings (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    meal_item_id BIGINT NOT NULL,
    available_quantity_kg DECIMAL(10,3) NOT NULL,
    safety_status ENUM(
        'PENDING_VERIFICATION',
        'VERIFIED',
        'REJECTED'
    ) NOT NULL DEFAULT 'PENDING_VERIFICATION',
    listing_status ENUM(
        'PENDING_VERIFICATION',
        'AVAILABLE',
        'EXPIRED',
        'CANCELLED',
        'COMPLETED'
    ) NOT NULL DEFAULT 'PENDING_VERIFICATION',
    verified_by BIGINT NULL,
    verified_at TIMESTAMP NULL,
    prepared_at DATETIME NULL,
    collection_deadline DATETIME NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_surplus_meal_item
        FOREIGN KEY (meal_item_id) REFERENCES meal_items(id),
    CONSTRAINT fk_surplus_verifier
        FOREIGN KEY (verified_by) REFERENCES users(id),
    CONSTRAINT chk_surplus_quantity
        CHECK (available_quantity_kg >= 0)
);

CREATE TABLE redistribution_records (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    surplus_listing_id BIGINT NOT NULL,
    recipient_id BIGINT NOT NULL,
    quantity_collected_kg DECIMAL(10,3) NOT NULL,
    status ENUM(
        'PENDING',
        'COLLECTED',
        'DELIVERED',
        'CANCELLED'
    ) NOT NULL DEFAULT 'PENDING',
    collected_at DATETIME NULL,
    delivered_at DATETIME NULL,
    recorded_by BIGINT NOT NULL,
    notes TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_redist_listing
        FOREIGN KEY (surplus_listing_id)
        REFERENCES surplus_listings(id),
    CONSTRAINT fk_redist_recipient
        FOREIGN KEY (recipient_id)
        REFERENCES recipient_partners(id),
    CONSTRAINT fk_redist_user
        FOREIGN KEY (recorded_by) REFERENCES users(id),
    CONSTRAINT chk_collected_quantity
        CHECK (quantity_collected_kg > 0)
);

CREATE TABLE audit_logs (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    user_id BIGINT NOT NULL,
    entity_type VARCHAR(80) NOT NULL,
    entity_id BIGINT NOT NULL,
    action VARCHAR(80) NOT NULL,
    details JSON NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_audit_user
        FOREIGN KEY (user_id) REFERENCES users(id)
);
```

### Important schema notes

-   `meal_sessions` has a unique date/meal-type constraint because the
    first release assumes one breakfast, lunch, and dinner session per
    day. Revisit this if the mess has multiple service slots.
-   `meal_items` stores measured preparation and actual leftover values.
-   `prediction_records` preserves prediction history rather than
    overwriting previous predictions.
-   `surplus_listings` is separate from `meal_items` because not all
    leftovers are eligible for redistribution.
-   `redistribution_records` stores actual handover events.
-   A production implementation must enforce that total collected
    quantity never exceeds the available listing quantity. Do this in a
    transaction with appropriate locking, not with a simple
    application-side check alone.
-   A production implementation should prevent a listing from becoming
    available without valid safety verification.
-   The `audit_logs` table helps trace sensitive status changes.
-   MySQL versions and storage engines differ in how constraints are
    enforced. Verify the actual database version and test constraints.

## 7.4 Relationship explanation

### `meal_sessions` to `meal_items`

One meal session can contain many food items. Each meal item belongs to
exactly one session.

Example:

-   Lunch on 5 December
    -   Rice: 25 kg
    -   Dal: 18 kg
    -   Chapati: 300 pieces

The MVP stores solid food in kilograms. If chapati or other count-based
items are included, either convert them to a consistent measured unit or
support a properly designed unit system later. Do not silently mix
kilograms, litres, and pieces.

### `food_items` to `meal_items`

One catalogue food item can appear in many meal sessions. The
`meal_items` table stores the quantity prepared and leftover for each
occurrence.

### `meal_items` to `prediction_records`

A meal item can have multiple predictions, for example from baseline_v1
and random_forest_v1. This preserves model comparisons and historical
predictions.

### `meal_items` to `surplus_listings`

A meal item may have no surplus listing, one listing, or multiple
listings if partial allocations are supported. The first implementation
may enforce one active listing per meal item to simplify inventory
accounting.

### `surplus_listings` to `redistribution_records`

One listing may be split among multiple recipients. The sum of collected
quantities must not exceed the listing's verified available quantity.

### `recipient_partners` to `redistribution_records`

A recipient can receive multiple redistribution deliveries over time.

------------------------------------------------------------------------

# 8. API Specification

All endpoints use `/api/v1`.

## 8.1 Authentication

  Method   Endpoint           Purpose
  -------- ------------------ ------------------------------------------
  POST     `/auth/register`   Create an authorized staff account
  POST     `/auth/login`      Authenticate and receive an access token
  GET      `/auth/me`         Get current user details

Public self-registration should not be enabled in the deployed hostel
system. Account creation should be restricted to an administrator.

## 8.2 Food catalogue

  Method   Endpoint             Purpose
  -------- -------------------- -------------------------
  POST     `/foods`             Add a food item
  GET      `/foods`             List food items
  GET      `/foods/{food_id}`   Get food details
  PATCH    `/foods/{food_id}`   Update food information

Example request:

``` json
{
  "name": "Rice",
  "category": "GRAIN",
  "unit": "kg"
}
```

## 8.3 Meal sessions

  -------------------------------------------------------------------------------------------
  Method                  Endpoint                                    Purpose
  ----------------------- ------------------------------------------- -----------------------
  POST                    `/meals`                                    Create a meal session

  GET                     `/meals`                                    List meal sessions

  GET                     `/meals/{meal_id}`                          Get meal details

  POST                    `/meals/{meal_id}/items`                    Add food prepared for a
                                                                      meal

  PATCH                   `/meals/{meal_id}/attendance`               Record actual
                                                                      attendance

  PATCH                   `/meals/{meal_id}/items/{item_id}/actual`   Record actual leftover
  -------------------------------------------------------------------------------------------

Example meal request:

``` json
{
  "meal_date": "2026-12-05",
  "meal_type": "LUNCH",
  "expected_attendance": 180,
  "special_event": false
}
```

Example meal-item request:

``` json
{
  "food_item_id": 1,
  "prepared_quantity_kg": 24.500
}
```

Example actual result:

``` json
{
  "actual_attendance": 165,
  "actual_leftover_kg": 3.250
}
```

## 8.4 Predictions

  -------------------------------------------------------------------------------
  Method                  Endpoint                        Purpose
  ----------------------- ------------------------------- -----------------------
  POST                    `/predictions/meal/{meal_id}`   Generate predictions
                                                          for the meal

  GET                     `/predictions/meal/{meal_id}`   Retrieve saved
                                                          predictions
  -------------------------------------------------------------------------------

Illustrative response:

``` json
{
  "meal_id": 12,
  "predictions": [
    {
      "meal_item_id": 55,
      "food_name": "Rice",
      "prepared_quantity_kg": 24.5,
      "predicted_leftover_kg": 3.2,
      "model_name": "historical_baseline",
      "model_version": "baseline_v1"
    }
  ]
}
```

The predicted value above is an example only.

## 8.5 Surplus and redistribution

  ---------------------------------------------------------------------------------
  Method                  Endpoint                          Purpose
  ----------------------- --------------------------------- -----------------------
  POST                    `/surplus`                        Create a surplus
                                                            listing

  GET                     `/surplus`                        List surplus listings

  GET                     `/surplus/{id}`                   Get listing details

  PATCH                   `/surplus/{id}/verification`      Record safety
                                                            verification decision

  POST                    `/surplus/{id}/redistributions`   Record a
                                                            collection/delivery
                                                            allocation

  GET                     `/redistributions`                View redistribution
                                                            history
  ---------------------------------------------------------------------------------

## 8.6 Analytics

  Method   Endpoint                  Purpose
  -------- ------------------------- -------------------------------------
  GET      `/analytics/daily`        Daily food statistics
  GET      `/analytics/weekly`       Weekly waste trends
  GET      `/analytics/food-items`   Waste by food item
  GET      `/analytics/impact`       Redistribution and estimated impact

## 8.7 API design conventions

-   Use appropriate HTTP status codes.
-   Return consistent error response formats.
-   Validate all IDs and quantities.
-   Use pagination for list endpoints when records grow.
-   Restrict writes to authorized roles.
-   Avoid accepting a user ID from the client when it can be obtained
    from the authenticated token.
-   Use transactions for multi-table business operations.
-   Add idempotency protection where retrying a request could create
    duplicate handovers.

------------------------------------------------------------------------

# 9. Machine Learning Specification

## 9.1 ML problem

**Task:** Supervised regression.

**Prediction target:** `actual_leftover_kg`.

**Prediction unit:** One food item in one meal session.

Given information available before the meal, estimate the quantity of
food likely to remain after the meal.

## 9.2 Example training record

  Feature                       Example
  ----------------------------- ------------
  meal_date                     2026-12-05
  day_of_week                   Saturday
  meal_type                     LUNCH
  food_item                     Rice
  expected_attendance           180
  prepared_quantity_kg          24.5
  special_event                 False
  historical_average_leftover   3.1
  actual_leftover_kg (target)   3.2

These values are illustrative.

## 9.3 Feature availability and leakage rules

At prediction time, the model may use:

-   Food item.
-   Meal type.
-   Day of week.
-   Expected attendance.
-   Prepared quantity, if already measured before inference.
-   Special-event indicator.
-   Historical leftover statistics calculated only from past records.
-   Other information genuinely available before the meal.

It must not use:

-   Actual attendance, if prediction is made before the meal.
-   Actual leftover quantity.
-   Any post-meal measurement.
-   Future records or aggregates that include the target meal.

If predictions are made at different stages, define the prediction
timestamp and available features explicitly.

## 9.4 Data collection strategy

The primary dataset must come from the actual hostel mess.

Collect one row per food item per meal session. Record every meal,
including meals with zero leftovers. Do not selectively record only
wasteful meals.

Recommended fields:

-   Date.
-   Meal type.
-   Food item.
-   Expected attendance.
-   Actual attendance.
-   Prepared quantity.
-   Actual leftover quantity.
-   Special event or holiday indicator.
-   Menu or recipe changes where relevant.
-   Preparation and measurement timestamps.
-   Notes about unusual circumstances.

### Data collection target

Aim for 8--12 weeks of consistent data before making strong claims about
model quality. This is a collection target, not a guarantee of
statistical sufficiency. The number of records, number of distinct
dates, variety of menus, missing values, and repeated patterns all
matter.

### Data sources

1.  Real hostel mess records, collected with permission.
2.  Historical records if they are sufficiently consistent and
    documented.
3.  Synthetic records for API development, testing, and pipeline checks.
4.  Published studies for background research and feature ideas.

Synthetic records must be clearly labelled and excluded from claims
about real-world performance. External datasets should not be mixed into
the hostel training set without checking their definitions, measurement
units, and domain compatibility.

## 9.5 Data quality checks

-   Quantities must be non-negative.
-   Actual leftover must not exceed prepared quantity without an
    explicit correction or explanation.
-   Attendance must be non-negative.
-   Food and meal identifiers must exist.
-   Units must be consistent.
-   Duplicate meal-item records must be detected.
-   Missing target values must not be treated as zero.
-   Outliers must be investigated, not automatically deleted.
-   Data corrections should be traceable.

## 9.6 Model development stages

### Stage 1: Historical baseline

Calculate historical average leftovers by relevant groups, such as food
item and meal type. Use only records available before the prediction
date.

This is the first benchmark.

### Stage 2: Simple regression model

Try a simple regression model to establish whether the available
features contain useful signal.

### Stage 3: Random Forest Regressor

Use it to model nonlinear patterns in tabular data.

### Stage 4: XGBoost Regressor

Compare it with the baseline and Random Forest. Use it only if it
improves future-data performance and is maintainable.

Do not begin with deep learning. The initial dataset is likely to be
small and structured.

## 9.7 Train, validation, and test split

Use a chronological split.

For example, if there are 12 weeks of data:

-   Earliest 8 weeks: training.
-   Following 2 weeks: validation.
-   Latest 2 weeks: final test.

Adjust these periods based on actual data volume. Do not randomly split
meal rows because records from the same date or repeated menu patterns
can leak information across splits.

All historical aggregates and preprocessing must be fitted using
training data only, then applied to validation and test data without
looking into the future.

## 9.8 Evaluation metrics

### MAE

Mean Absolute Error reports the average absolute error in kilograms.

\[ MAE =
`\frac{1}{n}`{=tex}`\sum`{=tex}\_{i=1}\^{n}\|y_i-`\hat{y}`{=tex}\_i\| \]

Example: MAE of 0.8 kg means predictions differ from actual leftovers by
0.8 kg on average.

### RMSE

Root Mean Squared Error penalizes large errors more heavily.

\[ RMSE = `\sqrt{\frac{1}{n}\sum_{i=1}^{n}(y_i-\hat{y}_i)^2}`{=tex} \]

### WAPE

Weighted Absolute Percentage Error compares total absolute error with
total actual quantity.

\[ WAPE =
`\frac{\sum_i |y_i-\hat{y}_i|}{\sum_i |y_i|}`{=tex}`\times100`{=tex} \]

If the denominator is zero, report the metric as undefined for that
evaluation slice rather than inventing a value.

### Bias

Track whether the model systematically overpredicts or underpredicts
leftovers.

Compare every model against the historical baseline on the same
chronological test period. Do not select a model based only on training
performance.

## 9.9 Prediction constraints

-   Predicted leftover cannot be negative.
-   Predicted leftover should not exceed prepared quantity.
-   Apply these constraints transparently at inference time.
-   Record the raw model prediction as well if clipping is applied, so
    evaluation remains honest.
-   Predictions are decision support, not instructions to prepare or
    redistribute food automatically.

## 9.10 Model integration

Training and inference are separate processes.

``` text
Historical meal data
       |
       v
Training script
       |
       v
Preprocessing + trained model
       |
       v
Versioned model artifact
       |
       v
FastAPI prediction service
       |
       v
Prediction record in MySQL
```

The API loads a validated model artifact and performs inference. It
should not train a model during an ordinary user request.

Save model metadata:

-   Model name.
-   Model version.
-   Training date.
-   Training data date range.
-   Feature list.
-   Evaluation metrics.
-   Preprocessing version.
-   Artifact location.

------------------------------------------------------------------------

# 10. Redistribution and Food-Safety Logic

## 10.1 Important distinction

A predicted leftover is not the same as available surplus.

A measured leftover is not automatically safe to redistribute.

The workflow must be:

``` text
Predicted leftover
       |
       v
Actual leftover measured
       |
       v
Potential surplus identified
       |
       v
Human safety verification
       |
       +---- Rejected / not eligible
       |
       v
Approved surplus listing
       |
       v
Recipient and quantity allocation
       |
       v
Collection and delivery recorded
```

## 10.2 Safety verification

The application should record the responsible verifier, verification
time, relevant handling details, and decision. The exact safety
checklist must be developed with qualified hostel food-safety personnel
and applicable local requirements.

The ML model must never make the safety decision.

## 10.3 Redistribution accounting

For every listing:

-   Available quantity is recorded.
-   Each allocation is associated with a recipient.
-   Collection and delivery are separate states.
-   Total allocated/collected quantity must not exceed available
    quantity.
-   Cancelled allocations must not count as delivered.
-   Partial fulfilment must be supported.
-   All changes should be auditable.

## 10.4 Impact calculation

Track at least:

-   Total food prepared.
-   Total actual leftovers.
-   Total verified surplus.
-   Total collected.
-   Total delivered.
-   Total discarded, where measured.
-   Estimated meals supported, only if a defensible serving-size
    assumption is documented.

Do not automatically label every delivered kilogram as food waste
prevented. Some food may otherwise have been stored or reused. Record
the counterfactual or label the metric as an estimate.

------------------------------------------------------------------------

# 11. Analytics and Reporting

The MVP should provide:

## Daily report

-   Meal count.
-   Expected and actual attendance.
-   Total prepared quantity.
-   Total actual leftovers.
-   Predicted versus actual leftovers.
-   Verified surplus.
-   Quantity collected and delivered.

## Weekly report

-   Waste trend over time.
-   Food items with highest leftover quantities.
-   Meal types with highest leftover quantities.
-   Prediction error trend.
-   Redistribution completion rate.

## Food-item report

-   Number of appearances.
-   Average prepared quantity.
-   Average leftover quantity.
-   Leftover-to-prepared ratio.
-   Prediction error.

Use clear units and state whether figures are measured, predicted, or
estimated.

------------------------------------------------------------------------

# 12. Testing Strategy

## 12.1 Unit tests

Test individual functions and business rules:

-   Quantity validation.
-   Attendance validation.
-   Prediction clipping.
-   Surplus eligibility transitions.
-   Redistribution quantity limits.
-   Analytics calculations.

## 12.2 API tests

Test:

-   Health endpoint.
-   Authentication.
-   Food creation and retrieval.
-   Meal creation.
-   Meal-item creation.
-   Attendance updates.
-   Actual leftover recording.
-   Prediction generation.
-   Safety verification.
-   Redistribution creation and status updates.
-   Authorization failures.

## 12.3 Database tests

Use a dedicated test database. Test foreign keys, unique constraints,
transaction rollback, and concurrent allocation behavior.

## 12.4 ML tests

-   Feature schema validation.
-   No negative predictions after post-processing.
-   No prediction above prepared quantity after post-processing.
-   Reproducible training pipeline.
-   Chronological split correctness.
-   Baseline comparison.
-   Model artifact load and inference.

------------------------------------------------------------------------

# 13. Evaluation of Real-World Impact

The project is successful only if it works in a real operational
setting.

Track:

  -----------------------------------------------------------------------
  Metric                              Definition
  ----------------------------------- -----------------------------------
  Data completeness                   Percentage of meal-item records
                                      with required fields

  Prediction MAE                      Average error in leftover kilograms

  Baseline improvement                Model improvement over historical
                                      baseline

  Verified surplus                    Quantity approved for
                                      redistribution

  Delivered quantity                  Quantity confirmed as delivered

  Listing completion rate             Completed listings / eligible
                                      listings

  Recorded disposal                   Quantity actually discarded, where
                                      measured

  Estimated waste avoided             Clearly labelled estimate based on
                                      documented counterfactual
  -----------------------------------------------------------------------

Do not claim a reduction in food waste without a defensible
before-and-after comparison or other appropriate evaluation design.

------------------------------------------------------------------------

# 14. Project Folder Structure

Create folders as the project grows. This is the intended target
structure, not a requirement to create every empty file immediately.

``` text
FoodSaver/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/
│   │   │   └── routes/
│   │   │       ├── health.py
│   │   │       ├── auth.py
│   │   │       ├── foods.py
│   │   │       ├── meals.py
│   │   │       ├── predictions.py
│   │   │       ├── surplus.py
│   │   │       └── analytics.py
│   │   ├── core/
│   │   │   └── config.py
│   │   ├── db/
│   │   │   ├── database.py
│   │   │   └── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   │   ├── prediction_service.py
│   │   │   ├── redistribution_service.py
│   │   │   └── analytics_service.py
│   │   └── ml/
│   │       ├── training/
│   │       ├── inference/
│   │       └── artifacts/
│   ├── tests/
│   └── requirements.txt
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── sample/
│
├── notebooks/
│   └── exploratory_analysis.ipynb
│
├── docs/
├── README.md
└── .gitignore
```

Never commit real personal data, passwords, `.env` files, or sensitive
hostel records to a public repository. Use anonymized or aggregated data
for public demonstrations.

------------------------------------------------------------------------

# 15. Development Roadmap

  -----------------------------------------------------------------------
  Phase                   Deliverable             Concepts learned
  ----------------------- ----------------------- -----------------------
  1                       FastAPI foundation and  Project structure,
                          health check            routing, virtual
                                                  environments

  2                       MySQL connection and    Database connections,
                          SQLAlchemy setup        ORM

  3                       Food catalogue          CRUD, validation, API
                                                  design

  4                       Meal sessions and meal  Relationships, foreign
                          items                   keys, transactions

  5                       Actual attendance and   Business rules, data
                          leftovers               quality

  6                       Data export and         Pandas, EDA,
                          exploration             visualization

  7                       Historical prediction   Statistics, time-aware
                          baseline                features

  8                       ML model comparison     Regression, feature
                                                  engineering, evaluation

  9                       Prediction API          Model serialization,
                          integration             inference

  10                      Surplus verification    State transitions,
                          workflow                audit trail

  11                      Redistribution records  Transactions,
                                                  allocation constraints

  12                      Analytics and reports   SQL aggregation,
                                                  metrics

  13                      Testing and deployment  Pytest, Docker,
                                                  deployment
  -----------------------------------------------------------------------

------------------------------------------------------------------------

# 16. Current First Task: Backend Foundation

The first task is intentionally small. Do not start with the ML model or
database schema implementation before the API foundation works.

## Step 1: Create project

``` powershell
mkdir FoodSaver
cd FoodSaver

mkdir backend
cd backend

python -m venv .venv
.venv\Scripts\activate

mkdir app
mkdir app\api
mkdir app\api\routes
mkdir tests
```

Create:

``` text
backend/
├── app/
│   ├── __init__.py
│   ├── main.py
│   └── api/
│       ├── __init__.py
│       └── routes/
│           ├── __init__.py
│           └── health.py
├── tests/
│   └── test_health.py
└── requirements.txt
```

## Step 2: Install dependencies

`requirements.txt`:

``` text
fastapi
uvicorn[standard]
pytest
httpx
```

Install:

``` powershell
pip install -r requirements.txt
```

## Step 3: Health endpoint

`app/api/routes/health.py`:

``` python
from fastapi import APIRouter

router = APIRouter()

@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "FoodSaver"
    }
```

`app/main.py`:

``` python
from fastapi import FastAPI
from app.api.routes.health import router as health_router

app = FastAPI(
    title="FoodSaver API",
    description="Hostel Food Waste Prediction and Redistribution",
    version="1.0.0"
)

app.include_router(health_router)
```

## Step 4: Run the server

``` powershell
uvicorn app.main:app --reload
```

Check:

-   `http://127.0.0.1:8000/health`
-   `http://127.0.0.1:8000/docs`

Expected health response:

``` json
{
  "status": "healthy",
  "application": "FoodSaver"
}
```

## Step 5: Add a test

`tests/test_health.py`:

``` python
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "application": "FoodSaver"
    }
```

Run:

``` powershell
pytest -v
```

**Task 01 is complete when the server starts, `/health` responds
correctly, `/docs` loads, and the test passes.**

------------------------------------------------------------------------

# 17. Working Method and Engineering Rules

The project will be built incrementally.

For each feature:

1.  Understand the requirement.
2.  Design the smallest useful implementation.
3.  Attempt the implementation independently.
4.  Use hints before requesting a complete solution.
5.  Test the feature.
6.  Understand the code and explain the design decisions.
7.  Commit the working version to Git.
8.  Move to the next feature.

## Rules we will follow

-   No unnecessary frontend work.
-   No ML before collecting meaningful data.
-   No synthetic-data performance claims.
-   No data leakage.
-   No prediction treated as a food-safety decision.
-   No microservices for the single-hostel MVP.
-   No technology added just for CV keywords.
-   Every major feature must have tests.
-   Every prediction must be traceable to a model version.
-   Every redistribution quantity must be auditable.

------------------------------------------------------------------------

# 18. CV and Portfolio Positioning

A strong final project description should be based on what is actually
implemented and measured.

Potential future CV description, to be updated only after completion:

**FoodSaver --- Hostel Food Surplus Prediction & Redistribution
Platform**

-   Developed a FastAPI and MySQL platform to record hostel meal
    operations, predict surplus food quantities, and track verified
    redistribution.
-   Built and evaluated regression models against a historical baseline
    using chronological validation.
-   Implemented auditable surplus verification and redistribution
    workflows with quantity constraints.
-   Measured prediction error, redistribution completion, and
    operational food-waste metrics using real hostel data.

Do not claim model accuracy, tonnes of food saved, NGO partnerships, or
deployment until those outcomes have actually been achieved.

------------------------------------------------------------------------

# 19. Immediate Next Steps

1.  Complete the FastAPI health endpoint and test.
2.  Set up MySQL locally.
3.  Implement the database connection and SQLAlchemy base.
4.  Create the `FoodItem` model and migration.
5.  Build food catalogue CRUD endpoints.
6.  Implement meal sessions and meal items.
7.  Begin collecting real hostel data with permission.

**Next coding milestone:** MySQL connection + SQLAlchemy setup + first
`FoodItem` table.

------------------------------------------------------------------------

**End of FoodSaver Project Specification v1.0**
