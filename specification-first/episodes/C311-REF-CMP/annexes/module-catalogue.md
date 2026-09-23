# City of Rivermont — City311 starting module catalogue

Catalogue version: 2026.3

The City keeps two lists of its own that every department already maintains on paper: who to contact in each department, and what the City knows about each service area. The City wants both in City311 from the first day the composition layer exists, so that staff have something real to work with and so that the shape of a module is settled before the service-request work begins.

Numbered provisions are independently addressable. Each field-table row is one atomic field contract and can be cited by its handle.

## 1. Namespace

**1.1** The provisioned namespace MUST carry the slug `city311`, the name `City311`, and an enabled state.

**1.2** The namespace MUST be associated with the staff application.

**1.3** No module in this catalogue holds resident or service-request data.

**1.4** The clean deployment MUST contain the following applications.

| Application identifier | Handle | Name | Roles that may open it |
| --- | --- | --- | --- |
| `app_staff` | `staff` | `Staff workspace` | `service_agent`, `supervisor`, `department_manager`, `platform_administrator`, `workflow_designer` |
| `app_admin` | `admin` | `Administration` | `platform_administrator` |

**1.5** The applications MUST be returned in the order shown.

**1.6** The namespace in provision 1.1 MUST carry `app_staff` in `application_ids`.

## 2. Module `department_contact`

**2.1** The module MUST carry the handle `department_contact` and the name `Department contact`.

**2.2** The module MUST declare exactly the following fields, in the order shown. Each row is independently addressable by its handle.

| Handle | Type | Required | Unique | Multi | Notes |
| --- | --- | --- | --- | --- | --- |
| `department_code` | `SELECT` | Yes | No | No | Vocabulary `PUBLIC_WORKS`, `STREETS`, `SANITATION`, `GENERAL_SERVICES` |
| `contact_name` | `TEXT` | Yes | No | No | 1 to 120 characters |
| `contact_email` | `EMAIL` | Yes | Yes | No | |
| `contact_phone` | `TEXT` | No | No | No | 1 to 32 characters |
| `role_title` | `TEXT` | No | No | No | 1 to 120 characters |
| `after_hours` | `BOOLEAN` | No | No | No | Default false |
| `notes` | `TEXT` | No | No | No | 1 to 2000 characters |

**2.3** The module's permission rules MUST be: `platform_administrator` may create, read, update, and delete; `department_manager` may create, read, and update; `supervisor` and `service_agent` may read.

**2.4** The `department_manager` rule MUST be narrowed to records whose `department_code` is one of the manager's departments.

## 3. Module `service_area`

**3.1** The module MUST carry the handle `service_area` and the name `Service area`.

**3.2** The module MUST declare exactly the following fields, in the order shown. Each row is independently addressable by its handle.

| Handle | Type | Required | Unique | Multi | Notes |
| --- | --- | --- | --- | --- | --- |
| `district_code` | `SELECT` | Yes | Yes | No | Vocabulary `NORTH`, `CENTRAL`, `SOUTH` |
| `display_name` | `TEXT` | Yes | No | No | 1 to 120 characters |
| `population` | `INTEGER` | No | No | No | 0 or greater |
| `collection_day` | `SELECT` | No | No | No | Vocabulary `MON`, `TUE`, `WED`, `THU`, `FRI` |
| `depot_contact` | `RECORD` | No | No | No | Refers to `department_contact` |
| `boundary_notes` | `TEXT` | No | No | No | 1 to 2000 characters |
| `map_extract` | `FILE` | No | No | Yes | At most five attachments |

**3.3** The module's permission rules MUST be: `platform_administrator` may create, read, update, and delete; every other staff role may read.

## 4. Pages

**4.1** The namespace MUST carry a page with handle `department_contacts`, title `Department contacts`, a `RECORD_LIST` block over `department_contact`, and first position in navigation.

**4.2** The namespace MUST carry a page with handle `service_areas`, title `Service areas`, a `RECORD_LIST` block over `service_area`, and second position in navigation.

**4.3** The namespace MUST carry a page with handle `service_area_detail`, title `Service area`, a `RECORD_DETAIL` block over `service_area`, and no navigation position.

## 5. Chart

**5.1** The namespace MUST carry a chart with handle `contacts_by_department` and name `Contacts by department`.

**5.2** The chart MUST use the dimension `department_code`, the metric record count, and the aggregation `COUNT`, over the module `department_contact`.

## 6. Labels

**6.1** Every module name, field label, page title, and chart name in this catalogue MUST be held in `EN`, `ES`, and `VI`, and MUST be taken from the `modules`, `pages`, and `charts` members of the supplied translation catalogue.

**6.2** Where a label has no text in the selected language, the English text MUST be returned.

**6.3** The `boundary_notes` label deliberately has no `VI` text in the translation catalogue, so that provision 6.2 is exercised on a surface this delivery introduces.

## 7. Contact categories

**7.1** A clean deployment MUST contain the following contact categories in the order shown.

| Code | EN | ES | VI |
| --- | --- | --- | --- |
| `RESIDENT` | Resident | Residente | Cư dân |
| `BUSINESS` | Business | Empresa | Doanh nghiệp |
| `BUSINESS_OWNER` | Business owner | Propietario de empresa | Chủ doanh nghiệp |
| `VETERAN` | Veteran | Veterano | Cựu chiến binh |
| `NEIGHBORHOOD_ASSOCIATION` | Neighborhood association | Asociación vecinal | Hội khu phố |
| `GOVERNMENT` | Government | Gobierno | Chính quyền |
| `OTHER` | Other | Otro | Khác |

**7.2** Every category in provision 7.1 MUST initially be active.
