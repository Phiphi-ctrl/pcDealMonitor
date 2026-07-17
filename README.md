# PC Deal Monitor

A terminal-based PC component price tracker and deal-monitoring application.

Current version: 0.0.0
Development status: Planning and initial implementation
Primary interface: Terminal / command line
Initial region: Austria and nearby EU markets
Initial currency: EUR

# 1. Project overview

PC Deal Monitor is a terminal application for planning a PC build and monitoring the prices of its components across online shops, comparison services, and marketplaces.

The user defines the exact components they want to purchase, together with acceptable prices, required product characteristics, and excluded characteristics. The application searches supported sources, identifies relevant listings, calculates the effective purchase price, and presents the lowest valid price for each component.

The program should eventually run continuously or on a schedule, store observed prices, detect meaningful price changes, and alert the user when a desirable deal appears.

The initial purpose of the project is to monitor the components of one personal PC build. The architecture should nevertheless allow additional builds, product categories, stores, marketplaces, and notification methods to be added later.

⸻

# 2. Core problem

PC component prices are distributed across many websites and can change considerably over time.

Manually checking every component creates several problems:

* Each component must be searched for separately.
* Different stores use inconsistent product names.
* Shipping costs may make an apparently cheap listing more expensive.
* Marketplace results often contain incorrect variants, incomplete products, auctions, or defective items.
* Price comparison websites do not necessarily include every marketplace or retailer.
* It is difficult to remember previous prices and identify genuine price trends.
* A low item price does not automatically mean that a listing is a good or safe deal.
* The total price of the complete build is difficult to track as prices change.

PC Deal Monitor should collect this information in one place and help the user decide when a component is worth purchasing.

⸻

# 3. Initial project goal

The initial goal is to create a local terminal application that allows the user to:

1. Define a PC build.
2. Add exact component models to that build.
3. Define target and maximum prices for each component.
4. Display the target price of the complete build.
5. Search supported sources for matching listings.
6. Reject clearly incorrect or unsuitable listings.
7. display the best current listing for every component.
8. Calculate the current estimated price of the complete build.
9. Store observed prices for later comparison.
10. Mark components as purchased.

⸻

# 4. MVP 0.0.0 definition

Version 0.0.0 is the first functioning local prototype.

It is not expected to scrape every desired website or provide reliable real-time deal monitoring. Its purpose is to establish the application’s structure, data model, command-line interface, and local storage.

Version 0.0.0 must support

* Creating a PC build.
* Viewing existing builds.
* Adding components to a build.
* Editing component information.
* Removing components.
* Defining target and maximum prices.
* Defining search, required, and excluded terms.
* Calculating the target build price.
* Saving data locally.
* Loading saved data after restarting the application.
* Printing a readable build overview in the terminal.
* Marking a component as purchased.
* Recording the purchase price of a purchased component.

Version 0.0.0 may support

* Manually adding a discovered listing.
* Recording a manually observed price.
* Displaying the cheapest manually recorded listing.
* Exporting a build to JSON.
* Importing a build from JSON.

Version 0.0.0 does not need to support

* Continuous web scraping.
* Automatic API access.
* Browser automation.
* Email or mobile notifications.
* Advanced price-history analysis.
* Automatic currency conversion.
* Machine-learning or LLM-based product matching.
* A graphical interface.
* Multiple users.
* Cloud synchronization.
* User accounts.

These features belong to later versions.

⸻

# 5. Guiding principles

## 5.1 Start locally

The first version should work entirely on the user’s computer.

It should not require:

* A remote database.
* A web server.
* An account system.
* A cloud service.
* A paid API.

## 5.2 Build one layer at a time

The project should initially focus on storing and displaying a PC build correctly.

Scrapers should only be added after the following are stable:

* Data model.
* Database.
* Build-management commands.
* Component-management commands.
* Terminal output.
* Price evaluation logic.

## 5.3 Keep providers independent

Every website, store, marketplace, or API should be implemented as an independent provider.

A problem with the Amazon provider should not break the Geizhals or eBay providers.

## 5.4 Normalize provider results

All providers should convert their results into one shared Listing format.

The rest of the application should not need to know whether a listing came from:

* An official API.
* An HTML scraper.
* A price-comparison service.
* A marketplace.
* A manually entered result.

## 5.5 Prefer deterministic matching

The first matching system should use clear, inspectable rules.

For example:

* Manufacturer part number matches.
* Required terms are present.
* Excluded terms are absent.
* Capacity matches.
* Product condition is accepted.
* Listing ships to the selected region.

Fuzzy matching and LLM-assisted classification may be added later.

## 5.6 Store history from the beginning

Even if version 0.0.0 only accepts manually entered prices, observations should be stored with timestamps.

This prevents the database from needing a major redesign when automatic monitoring is introduced.

⸻

# 6. Primary user workflow

The expected initial workflow is:

1. Start the application.
2. Create a new PC build.
3. Give the build a name and overall budget.
4. Add all intended components.
5. Define the exact model and manufacturer part number where available.
6. Define target and maximum prices.
7. Add search terms, required terms, and excluded terms.
8. Display the complete build.
9. Review the target build cost.
10. Later, run searches for all unpurchased components.
11. Review the best matching listings.
12. Purchase a component when a sufficiently good deal appears.
13. Mark that component as purchased.
14. Continue monitoring the remaining components.

⸻

# 7. Build structure

A build represents one complete planned computer.

A build should contain:

Field	Description
id	Unique internal identifier
name	Human-readable build name
description	Optional build description
budget	Maximum desired total budget
currency	Default currency, initially EUR
region	Intended shopping region
created_at	Creation timestamp
updated_at	Last modification timestamp
components	Components assigned to the build

Example:

name: Main Gaming PC
description: High-end gaming and local AI workstation
budget: 2200.00
currency: EUR
region: AT

The program should eventually support multiple builds, such as:

* Main Gaming PC
* Budget Alternative
* White Build
* Black Build
* Future Upgrade
* Test Build

⸻

# 8. Component structure

A component represents one intended part of a build.

Each component should contain:

Field	Description
id	Unique internal identifier
build_id	Build containing the component
category	CPU, GPU, memory, motherboard, and so on
manufacturer	Product manufacturer
model	Exact model name
part_number	Manufacturer product number
quantity	Required quantity
target_price	Price considered a good purchase
maximum_price	Highest acceptable purchase price
currency	Price currency
condition	New, used, refurbished, or any
search_terms	Queries sent to providers
required_terms	Terms required in a valid result
excluded_terms	Terms that invalidate a result
purchased	Whether the component has been purchased
purchase_price	Actual purchase price
purchase_date	Date of purchase
purchase_source	Store or seller
notes	Additional user notes

Example:

category: memory
manufacturer: G.Skill
model: Trident Z5 Neo RGB 32 GB DDR5-6000 CL30
part_number: F5-6000J3038F16GX2-TZ5NR
quantity: 1
target_price: 200.00
maximum_price: 250.00
currency: EUR
condition: new

Example search configuration:

search_terms:
  - G.Skill Trident Z5 Neo RGB 32GB DDR5-6000 CL30
  - F5-6000J3038F16GX2-TZ5NR
required_terms:
  - 32GB
  - DDR5
  - 6000
  - CL30
  - EXPO
excluded_terms:
  - DDR4
  - SO-DIMM
  - single module
  - Intel XMP only
  - defective
  - for parts
  - empty box

⸻

# 9. Initial component categories

The application should begin with the following standard categories:

cpu
cpu_cooler
motherboard
memory
gpu
storage
case
power_supply
case_fan
monitor
accessory
other

Categories should not be hard-coded too rigidly. It should remain possible to add uncommon products without redesigning the database.

⸻

# 10. Price definitions

Each component can have several meaningful price values.

Target price

The price at which the component represents a good purchase.

Example:

Target price: €400

A result at or below this price should be highlighted positively.

Maximum acceptable price

The highest amount the user is willing to pay.

Example:

Maximum price: €430

A result above this amount should normally be classified as overpriced.

Suspiciously low price

A price that may indicate:

* A scam.
* A broken product.
* An accessory instead of the complete product.
* An empty box.
* A pricing mistake.
* A misleading listing.
* An auction with an unfinished bidding period.

This value may initially be calculated as a percentage of the target price or entered manually.

Example:

Suspicious below: €250

Purchase price

The actual amount paid once a component has been purchased.

⸻

# 11. Listing structure

A listing represents one observed offer from a provider.

Every provider should return the same normalized listing structure.

Field	Description
id	Unique listing observation identifier
component_id	Component associated with the result
provider	Source that returned the listing
external_id	Source-specific listing identifier
title	Listing title
item_price	Product price
shipping_price	Shipping cost
import_cost	Estimated import charges
discount	Known discount
total_price	Effective purchase price
currency	Listing currency
condition	New, used, refurbished, unknown
availability	In stock, unavailable, preorder, unknown
seller	Seller or retailer
seller_rating	Seller reputation when available
country	Seller or dispatch country
url	Listing URL
listing_type	Fixed price, auction, classified, unknown
match_score	Estimated confidence that the listing is correct
match_status	Exact, probable, possible, rejected
rejection_reason	Reason for rejecting the listing
observed_at	Observation timestamp

Example:

{
  "provider": "ebay",
  "title": "G.Skill Trident Z5 Neo RGB 32GB DDR5-6000 CL30",
  "item_price": 189.00,
  "shipping_price": 9.90,
  "import_cost": 0.00,
  "discount": 0.00,
  "total_price": 198.90,
  "currency": "EUR",
  "condition": "new",
  "availability": "in_stock",
  "listing_type": "fixed_price",
  "match_status": "exact"
}

⸻

# 12. Effective price calculation

Listings should be compared using their effective total cost rather than the displayed item price.

The initial calculation is:

effective price
= item price
+ shipping
+ estimated import costs
- known discounts

Potential future additions include:

* Payment fees.
* Currency-conversion fees.
* Cashback.
* Coupon codes.
* Bundle discounts.
* Seller-specific discounts.
* Tax differences.
* Travel or pickup cost.

The application should clearly distinguish between:

* Item price.
* Shipping price.
* Estimated additional cost.
* Effective total price.

⸻

# 13. Listing matching

Search results must be checked before being treated as valid offers.

Match statuses

Every listing should receive one of the following states:

exact
probable
possible
rejected

Exact match

An exact listing should satisfy strong evidence such as:

* Exact manufacturer part number found.
* Correct manufacturer and model.
* Required specifications match.
* No excluded terms are present.
* Correct capacity and quantity.
* Accepted condition.
* Correct product type.

Probable match

A probable listing appears to be correct but lacks one strong identifier.

Example:

* Product title contains the correct model and specifications.
* Manufacturer part number is not shown.
* No contradictory terms are present.

Possible match

A possible listing may be relevant but requires manual inspection.

Example:

* Product family matches.
* Exact variant is unclear.
* Capacity or colour is not visible.
* Title is incomplete.

Rejected match

A listing should be rejected when it contains clear contradictions.

Possible rejection reasons include:

wrong_capacity
wrong_generation
wrong_product_type
wrong_condition
wrong_model
wrong_colour
wrong_region
excluded_term
parts_only
empty_box
unacceptable_shipping
auction_not_supported
missing_required_term

⸻

# 14. Initial matching rules

Version 0.0.0 should allow matching rules to be stored even if automated matching is not yet implemented.

A future deterministic matcher should approximately follow this order:

1. Normalize the title.
2. Compare the manufacturer part number.
3. Check excluded terms.
4. Check required terms.
5. Compare manufacturer.
6. Compare model name.
7. Compare product specifications.
8. Compare condition.
9. Compare quantity.
10. Compare delivery region.
11. Assign a match score.
12. Assign a match status.
13. Store any rejection reason.

Example pseudocode:

def evaluate_listing(component, listing):
    if contains_excluded_term(component, listing):
        return MatchResult.rejected("excluded_term")
    if part_number_matches(component, listing):
        return MatchResult.exact()
    required_ratio = required_term_match_ratio(component, listing)
    if required_ratio == 1.0 and model_matches(component, listing):
        return MatchResult.probable()
    if required_ratio >= 0.6:
        return MatchResult.possible()
    return MatchResult.rejected("missing_required_term")

⸻

# 15. Price evaluation

Every valid listing should receive a price classification.

Initial classifications:

excellent
target
acceptable
overpriced
suspicious
unknown

Suggested rules

suspicious:
    total price is below the suspicious-price threshold
excellent:
    total price is substantially below the target price
target:
    total price is at or below the target price
acceptable:
    total price is above target but at or below maximum
overpriced:
    total price is above maximum
unknown:
    price cannot be evaluated

Example configuration:

target_price: 200.00
maximum_price: 250.00
suspicious_below: 120.00

Example output:

€109.00  SUSPICIOUS
€174.00  EXCELLENT
€199.00  TARGET
€229.00  ACCEPTABLE
€287.00  OVERPRICED

A suspiciously low listing should not automatically be recommended as the best deal.

⸻

# 16. Build price calculations

The application should calculate several totals.

Target build price

The sum of target prices for all components.

target build price
= sum(component target price × quantity)

Maximum build price

The sum of maximum acceptable prices.

maximum build price
= sum(component maximum price × quantity)

Current estimated build price

The sum of the cheapest valid current listing for every unpurchased component, plus the purchase price of purchased components.

current estimated build price
= purchased component costs
+ best valid prices of remaining components

Purchased total

The sum already spent.

Remaining estimated cost

The estimated price of all components that have not yet been purchased.

Budget difference

budget difference
= build budget - current estimated build price

⸻

# 17. Terminal interface

The application should initially use a standard command-line interface.

Possible application names:

pcdeal
pc-deal-monitor
partwatch
buildwatch

The working command name will be:

pcdeal

General help

pcdeal --help
pcdeal --version

Build commands

pcdeal build create
pcdeal build list
pcdeal build show <build>
pcdeal build edit <build>
pcdeal build rename <build>
pcdeal build delete <build>

Component commands

pcdeal part add <build>
pcdeal part list <build>
pcdeal part show <part>
pcdeal part edit <part>
pcdeal part remove <part>
pcdeal part purchase <part>
pcdeal part unpurchase <part>

Price commands

pcdeal price add <part>
pcdeal price history <part>
pcdeal price best <part>

Future search commands

pcdeal search
pcdeal search --build <build>
pcdeal search --part <part>
pcdeal search --provider <provider>

Future deal commands

pcdeal deals
pcdeal deals --build <build>
pcdeal deals --excellent
pcdeal deals --below-target

Future provider commands

pcdeal provider list
pcdeal provider enable <provider>
pcdeal provider disable <provider>
pcdeal provider status

⸻

# 18. Example terminal output

Build overview

MAIN GAMING PC
Budget: €2,200.00
Currency: EUR
Region: Austria
┌──────────────┬──────────────────────────────┬──────────┬──────────┬──────────────┐
│ Category     │ Component                    │ Target   │ Maximum  │ Status       │
├──────────────┼──────────────────────────────┼──────────┼──────────┼──────────────┤
│ CPU          │ AMD Ryzen 7 9800X3D          │ €400.00  │ €430.00  │ Searching    │
│ GPU          │ NVIDIA RTX 5070 Ti 16 GB     │ €850.00  │ €950.00  │ Searching    │
│ Motherboard  │ MSI MAG B850M Mortar WiFi    │ €180.00  │ €220.00  │ Searching    │
│ Memory       │ G.Skill 32 GB 6000 CL30 EXPO │ €200.00  │ €250.00  │ Searching    │
│ PSU          │ Corsair RM850e               │ €130.00  │ €155.00  │ Purchased    │
└──────────────┴──────────────────────────────┴──────────┴──────────┴──────────────┘
Target total:       €1,760.00
Maximum total:      €2,005.00
Purchased total:      €139.90
Remaining target:   €1,630.00
Budget remaining:   €2,060.10

Future search result

MEMORY — G.SKILL TRIDENT Z5 NEO RGB 32 GB DDR5-6000 CL30
1. €198.90 total — TARGET
   Provider: eBay
   Item:     €189.00
   Shipping: €9.90
   Match:    Exact
   Condition: New
2. €219.99 total — ACCEPTABLE
   Provider: Geizhals
   Item:     €219.99
   Shipping: Included
   Match:    Exact
   Condition: New
3. €109.00 total — SUSPICIOUS
   Provider: Marketplace
   Match:    Possible
   Reason:   Price unusually low; variant unclear

⸻

# 19. Local storage

SQLite is the preferred initial database.

Reasons:

* It requires no database server.
* It is included with Python.
* It stores data in one local file.
* It supports proper queries and relationships.
* It is sufficient for a single-user terminal application.
* It can store price history efficiently.
* It can later be migrated to another database if necessary.

Suggested database location:

data/pcdeal.db

The database file should not be committed to Git.

Suggested .gitignore entry:

data/*.db
data/*.sqlite
data/*.sqlite3

⸻

# 20. Initial database entities

Suggested initial tables:

builds
components
component_search_terms
component_required_terms
component_excluded_terms
listings
price_observations
purchases
providers
application_settings

For the first implementation, some related values may be stored as JSON to reduce complexity. They can be normalized into separate tables later.

Minimal initial tables

Version 0.0.0 only strictly requires:

builds
components
price_observations

⸻

# 21. Provider architecture

Each supported source should implement a common provider interface.

Conceptual interface:

from abc import ABC, abstractmethod
class PriceProvider(ABC):
    name: str
    @abstractmethod
    def search(self, component):
        """Return normalized listings for one component."""
        raise NotImplementedError
    @abstractmethod
    def health_check(self):
        """Return whether the provider currently appears operational."""
        raise NotImplementedError

Possible future providers:

geizhals
idealo
ebay
amazon
alternate
caseking
cyberport
notebooksbilliger
mindfactory
local_marketplace
manual

The first implemented provider should be selected based on:

* Availability of an official API or feed.
* Terms of service.
* Technical difficulty.
* Result quality.
* Relevance to Austrian and German shoppers.
* Rate limits.
* Reliability.

The manual provider can be implemented first. It allows listings to be added manually while the rest of the application is developed.

⸻

# 22. Website and API access

The project should prefer data sources in the following order:

1. Official public API.
2. Official affiliate or partner API.
3. Public structured feed.
4. Structured data embedded in a webpage.
5. Standard HTTP page retrieval and HTML parsing.
6. Browser automation as a last resort.

Before implementing a provider, the project should review:

* Website terms of service.
* robots.txt.
* API limits.
* Authentication requirements.
* Request limits.
* Permitted data storage.
* Affiliate requirements.
* Regional restrictions.

The application should not attempt to bypass:

* Authentication.
* CAPTCHAs.
* Access controls.
* Anti-bot challenges.
* Explicit technical restrictions.

⸻

# 23. Monitoring loop

A later version should run providers on individual schedules.

The application should not send requests in a continuous tight loop.

Conceptual monitoring logic:

while application_is_running:
    due_providers = scheduler.get_due_providers()
    for provider in due_providers:
        search_unpurchased_components(provider)
        provider.schedule_next_run()
    evaluate_new_deals()
    sleep_until_next_task()

Each provider should have its own interval.

Example:

providers:
  ebay:
    interval_minutes: 30
  geizhals:
    interval_minutes: 120
  idealo:
    interval_minutes: 120
  amazon:
    interval_minutes: 240

The final intervals should respect provider policies and technical limits.

⸻

# 24. Request safety and reliability

Future automatic providers should implement:

* Per-domain request limits.
* Request timeouts.
* Retry limits.
* Exponential backoff.
* Response caching.
* Duplicate detection.
* Structured error handling.
* Provider health status.
* Logging.
* User-agent identification where appropriate.
* Small request delays.
* Graceful handling of unavailable providers.

The program should never repeatedly retry a failing website without delay.

⸻

# 25. Price history

Every observed valid price should be stored with a timestamp.

This will eventually support:

current price
lowest observed price
highest observed price
first observed price
7-day average
30-day average
price change over time
number of observations
last successful observation

Potential future output:

RTX 5070 Ti price summary
Current best:       €879.00
Lowest observed:    €849.00
Highest observed:   €969.00
7-day average:      €901.40
30-day average:     €918.20
Change over 30 days: -4.3%

Price history should distinguish between:

* Different sellers.
* New and used products.
* Fixed-price and auction listings.
* Available and unavailable products.
* Exact and uncertain matches.

⸻

# 26. Deal detection

A deal represents a meaningful listing or price change.

Potential deal conditions:

* A listing falls below the target price.
* A listing reaches a new historical low.
* A price drops by more than a configured percentage.
* A previously unavailable component returns to stock.
* A new exact match appears.
* A highly rated seller offers the lowest price.
* The projected complete build falls below its budget.
* A fixed-price listing is substantially cheaper than the current average.
* An auction approaches its end below the target price.

The system should avoid repeatedly alerting the user about the same unchanged listing.

⸻

# 27. Alerts

Version 0.0.0 only needs terminal output.

Possible later alert channels:

terminal
desktop notification
email
Discord
Telegram
webhook
mobile push notification

An alert should contain:

* Component.
* Listing title.
* Provider.
* Item price.
* Shipping price.
* Effective total price.
* Price classification.
* Match confidence.
* Seller information where available.
* Direct listing URL.
* Reason the alert was triggered.

⸻

# 28. Purchased components

A component can be marked as purchased.

Purchase information should include:

Field	Description
purchase_price	Final amount paid
purchase_date	Purchase date
purchase_source	Store or seller
purchase_url	Original listing or product page
order_reference	Optional private order reference
warranty_months	Warranty length
notes	Additional information

Once purchased, a component should be excluded from automatic searches unless monitoring remains explicitly enabled.

Example:

CPU: AMD Ryzen 7 9800X3D
Status: Purchased
Purchase price: €398.90
Source: Example Store
Date: 2026-08-14
Warranty: 36 months

⸻

# 29. Configuration

Application-wide settings may later be stored in a configuration file.

Suggested format:

application:
  currency: EUR
  region: AT
  language: en
  database_path: data/pcdeal.db
monitoring:
  enabled: false
  default_interval_minutes: 120
matching:
  minimum_probable_score: 0.80
  minimum_possible_score: 0.55
logging:
  level: INFO
  file: logs/pcdeal.log

The application should provide reasonable defaults and should not require the user to edit configuration files for common actions.

⸻

# 30. Logging

The application should use structured logging from an early stage.

Useful log events include:

application_started
application_stopped
build_created
component_added
component_updated
component_removed
search_started
search_completed
provider_failed
listing_discovered
listing_rejected
price_changed
deal_detected
component_purchased

Sensitive purchase data should not be printed unnecessarily.

Suggested log location:

logs/pcdeal.log

⸻

# 31. Error handling

The program should fail clearly and recover gracefully.

Examples:

Build not found.
Component not found.
Target price must be greater than zero.
Maximum price cannot be lower than target price.
Could not connect to provider.
Provider returned an unexpected response.
Database could not be opened.
Listing currency is unsupported.

A provider failure should not terminate the entire monitoring process.

⸻

# 32. Suggested technology stack

Initial suggested stack:

Language: Python 3.12+
CLI: Typer
Terminal formatting: Rich
Database: SQLite
ORM: SQLAlchemy
Data validation: Pydantic
HTTP client: httpx
HTML parsing: Beautiful Soup or selectolax
Scheduling: APScheduler
Testing: pytest
Configuration: YAML or TOML
Logging: Python logging

Not every dependency is required for version 0.0.0.

A simpler first version may use:

Python
Typer
Rich
SQLite
SQLAlchemy
Pydantic
pytest

⸻

# 33. Suggested project structure

pc-deal-monitor/
├── README.md
├── pyproject.toml
├── .gitignore
├── docs/
│   ├── MVP_0.0.0.md
│   ├── architecture.md
│   └── providers.md
├── src/
│   └── pcdeal/
│       ├── __init__.py
│       ├── __main__.py
│       ├── cli.py
│       ├── config.py
│       ├── database.py
│       ├── models/
│       │   ├── build.py
│       │   ├── component.py
│       │   ├── listing.py
│       │   └── purchase.py
│       ├── services/
│       │   ├── build_service.py
│       │   ├── component_service.py
│       │   ├── price_service.py
│       │   └── matching_service.py
│       ├── providers/
│       │   ├── base.py
│       │   └── manual.py
│       ├── repositories/
│       │   ├── build_repository.py
│       │   ├── component_repository.py
│       │   └── listing_repository.py
│       └── ui/
│           └── terminal.py
├── tests/
│   ├── test_builds.py
│   ├── test_components.py
│   ├── test_prices.py
│   └── test_matching.py
├── data/
└── logs/

This structure is a direction rather than a strict requirement. The first implementation can begin with fewer modules and be separated as complexity grows.

⸻

# 34. Version roadmap

Version 0.0.0 — Project skeleton

Goal: create and persist a PC build.

Features:

* Project setup.
* Command-line entry point.
* SQLite connection.
* Build model.
* Component model.
* Create, read, update, and delete builds.
* Create, read, update, and delete components.
* Target and maximum prices.
* Purchased status.
* Terminal build overview.
* Basic tests.

Version 0.0.1 — Manual price tracking

Goal: store price observations without automatic web access.

Features:

* Manually add listings.
* Calculate effective price.
* Display the best listing.
* Store observation history.
* Display current estimated build price.
* Basic price classification.

Version 0.0.2 — Matching engine

Goal: evaluate whether a listing belongs to a component.

Features:

* Search terms.
* Required terms.
* Excluded terms.
* Manufacturer part-number matching.
* Match scores.
* Rejection reasons.
* Suspicious-price detection.

Version 0.1.0 — First automatic provider

Goal: retrieve real listings from one source.

Features:

* Shared provider interface.
* First API or scraper provider.
* Normalized listings.
* Provider-specific configuration.
* Request limits.
* Error handling.
* Provider tests.

Version 0.2.0 — Scheduled monitoring

Goal: monitor prices automatically.

Features:

* Scheduler.
* Individual provider intervals.
* Continuous terminal process.
* New-deal detection.
* Duplicate alert prevention.
* Logs and provider status.

Version 0.3.0 — Multiple providers

Goal: compare offers from several sources.

Features:

* Additional providers.
* Cross-provider comparison.
* Seller and shipping comparison.
* Provider health dashboard.
* Currency normalization where necessary.

Version 0.4.0 — Price intelligence

Goal: understand whether a price is genuinely good.

Features:

* Historical minimum.
* Moving averages.
* Percentage price changes.
* Trend detection.
* Price-drop events.
* Historical charts or exports.

Version 1.0.0 — Reliable buying assistant

Goal: provide a stable tool for monitoring and purchasing a complete build.

Features:

* Multiple reliable providers.
* Price history.
* Deal notifications.
* Purchased-component tracking.
* Complete-build budgeting.
* Import and export.
* Stable configuration.
* Documentation.
* Automated testing.

⸻

# 35. Version 0.0.0 implementation checklist

Project setup

* Create Git repository.
* Create Python project.
* Add pyproject.toml.
* Add .gitignore.
* Add source and test directories.
* Create CLI entry point.
* Add application version.

Database

* Create SQLite database connection.
* Create Build model.
* Create Component model.
* Create database initialization command.
* Add timestamps.
* Test saving and loading data.

Build management

* Create a build.
* List builds.
* Show one build.
* Edit a build.
* Rename a build.
* Delete a build.
* Add build budget.
* Add build currency.
* Add build region.

Component management

* Add a component.
* List components.
* Show one component.
* Edit a component.
* Remove a component.
* Add category.
* Add manufacturer.
* Add exact model.
* Add manufacturer part number.
* Add target price.
* Add maximum price.
* Add quantity.
* Add condition.
* Add notes.

Purchase tracking

* Mark a component as purchased.
* Record purchase price.
* Record purchase date.
* Record purchase source.
* Undo purchased status.

Terminal output

* Display build title.
* Display budget.
* Display component table.
* Display target total.
* Display maximum total.
* Display purchased total.
* Display remaining target cost.
* Clearly mark purchased components.
* Clearly handle missing values.

Testing

* Test build creation.
* Test component creation.
* Test build totals.
* Test purchase calculations.
* Test invalid prices.
* Test deletion behaviour.
* Test persistence after restart.

⸻

# 36. Definition of done for version 0.0.0

Version 0.0.0 is complete when the following workflow succeeds:

pcdeal build create
pcdeal part add main-gaming-pc
pcdeal part add main-gaming-pc
pcdeal build show main-gaming-pc
pcdeal part purchase corsair-rm850e
pcdeal build show main-gaming-pc

The application must:

1. Create the build.
2. Save the build to SQLite.
3. Add components.
4. Save their target and maximum prices.
5. Calculate target and maximum build totals.
6. Mark one component as purchased.
7. Include its purchase price in the build summary.
8. Preserve all information after the program is restarted.
9. Present the information clearly in the terminal.
10. Reject invalid price data without corrupting the database.

No automatic scraping is required for version 0.0.0.

⸻

# 37. Example first build

build:
  name: Main Gaming PC
  budget: 2200.00
  currency: EUR
  region: AT
components:
  - category: cpu
    manufacturer: AMD
    model: Ryzen 7 9800X3D
    target_price: 400.00
    maximum_price: 430.00
    condition: new
  - category: gpu
    manufacturer: NVIDIA
    model: GeForce RTX 5070 Ti 16 GB
    target_price: 850.00
    maximum_price: 950.00
    condition: new
  - category: memory
    manufacturer: G.Skill
    model: Trident Z5 Neo RGB 32 GB DDR5-6000 CL30
    target_price: 200.00
    maximum_price: 250.00
    condition: new
    required_terms:
      - 32GB
      - DDR5
      - 6000
      - CL30
      - EXPO
    excluded_terms:
      - DDR4
      - SO-DIMM
      - single stick
      - defective
      - for parts
  - category: power_supply
    manufacturer: Corsair
    model: RM850e 2025
    target_price: 130.00
    maximum_price: 155.00
    condition: new

⸻

# 38. Future questions to resolve

The following decisions do not block version 0.0.0, but should be revisited later:

* Which provider should be implemented first?
* Which providers permit automated access?
* Should auctions be included or excluded by default?
* How should used products be compared with new products?
* How should seller reputation affect ranking?
* How should import costs be estimated?
* Should colour variants be treated as separate components?
* Should multiple acceptable models be grouped as alternatives?
* Should bundles be supported?
* How should coupons and temporary discounts be represented?
* How long should old listings remain active?
* How should duplicate listings from different providers be identified?
* Should the application support non-PC products?
* Should the application eventually expose a local web dashboard?
* Should alerts be sent through Discord, Telegram, email, or desktop notifications?

⸻

# 39. Non-goals

At least during early development, this project is not intended to:

* Replace a general price-comparison company.
* Guarantee that a seller or listing is trustworthy.
* Automatically purchase products.
* Bypass website access restrictions.
* Solve CAPTCHAs.
* Circumvent rate limits.
* Predict future prices with certainty.
* Provide financial advice.
* Support every online store.
* Maintain second-by-second real-time prices.
* Eliminate the need for manual inspection before purchasing.

The application assists the user’s decision. It does not replace it.

⸻

# 40. Project summary

PC Deal Monitor will begin as a local terminal-based PC build tracker.

The first milestone is not web scraping. The first milestone is a reliable foundation that can represent:

* A complete PC build.
* Exact components.
* Desired prices.
* Search and matching requirements.
* Purchase status.
* Build totals.
* Historical price observations.

Once this foundation works, providers can be added one at a time.

The long-term result should be a personal buying assistant that monitors component prices, filters out unsuitable listings, detects genuine deals, and reports the current cost of completing the entire PC build.

⸻

# 41. Current implemented functionality

The current local prototype implements the version 0.0.0 foundation as a terminal application.

## 41.1 Application entry points

The CLI can be started from the project root with:

* `.venv/bin/pcdeal`
* `.venv/bin/python -m pcdeal`

Supported global commands:

* `pcdeal --help`
* `pcdeal --version`
* `pcdeal init`

`pcdeal --help` prints the detailed command reference, supported attributes, validation rules, examples, storage behavior, and current non-implemented features.

Running `src/pcdeal/cli.py` directly is not supported because the CLI is part of the `pcdeal` package and uses package-relative imports.

## 41.2 Local storage

The application stores data in SQLite.

Current storage behavior:

* Default database path: `data/pcdeal.db`
* Test or temporary database override: `PCDEAL_DB_PATH=/path/to/file.db`
* Database tables are initialized automatically when commands open a session.
* Build and component data persists after restarting the program.
* Local SQLite database files under `data/` are ignored by Git.

## 41.3 Build management

Implemented build commands:

* `pcdeal build create`
* `pcdeal build list`
* `pcdeal build show <build>`
* `pcdeal build edit <build>`
* `pcdeal build rename <build>`
* `pcdeal build delete <build>`

Builds can be referenced by generated slug or numeric ID.

Supported build fields:

* database ID
* name
* generated slug
* description
* budget
* currency
* region
* created timestamp
* updated timestamp

## 41.4 Component management

Implemented component commands:

* `pcdeal part add <build>`
* `pcdeal part list <build>`
* `pcdeal part show <part>`
* `pcdeal part edit <part>`
* `pcdeal part remove <part>`

Components can be referenced by generated slug or numeric ID. Numeric IDs are shown in component lists and build overviews so long generated slugs do not need to be copied from truncated terminal tables.

Supported component fields:

* database ID
* category
* manufacturer
* model
* manufacturer part number
* generated slug
* quantity
* target price
* maximum price
* currency
* condition
* notes
* search terms
* required terms
* excluded terms
* created timestamp
* updated timestamp

Search, required, and excluded terms are stored on the component for later matching work. Automated matching is not implemented yet.

## 41.5 Purchase tracking

Implemented purchase commands:

* `pcdeal part purchase <part>`
* `pcdeal part unpurchase <part>`

Supported purchase fields:

* purchased status
* purchase price
* purchase date
* purchase source

Purchased components are shown separately from planned components in build output and are included in purchased-total calculations.

## 41.6 Build overview and totals

`pcdeal build show <build>` prints a terminal overview with:

* build name
* build ID
* build slug
* budget
* currency
* region
* component table
* component IDs
* component status
* target total
* maximum total
* purchased total
* remaining target cost
* projected total
* budget difference

Terminal output uses Rich tables for readability.

## 41.7 Validation and error handling

The current CLI validates:

* required names and text fields
* positive prices
* positive quantities
* maximum price not lower than target price
* three-letter currency codes
* supported component conditions: `new`, `used`, `refurbished`, `any`
* missing builds and components
* purchase date format

Delete operations require confirmation unless `--yes` is provided.

## 41.8 Tests

The current test suite covers:

* CLI version output
* README definition-of-done workflow
* invalid price rejection
* build creation
* component creation
* persisted data after reopening the database
* build total calculations
* purchase calculations
* search, required, and excluded term storage
* deletion behavior

Run tests with:

* `.venv/bin/python -m pytest`

## 41.9 Not implemented yet

The current prototype does not yet implement:

* automatic web scraping
* provider APIs
* manual listing or price observation commands
* listing normalization
* deterministic matching
* price classification
* price history views
* scheduled monitoring
* alerts
* import or export commands
