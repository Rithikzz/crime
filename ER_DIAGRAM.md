# CRMS ER Diagram

This document contains the Entity-Relationship Diagram (ERD) for the Crime Record Management System database.

## Mermaid ER Diagram

```mermaid
erDiagram
    ROLES ||--o{ USERS : has
    DEPARTMENTS ||--o{ USERS : has
    USERS ||--o{ CASES : creates
    USERS ||--o{ CASES : assigned_to
    DEPARTMENTS ||--o{ CASES : owns

    USERS ||--o{ FIR : reports
    USERS ||--o{ FIR : verifies
    CASES ||--o| FIR : linked_from_fir

    CASES ||--o{ EVIDENCE : contains
    EVIDENCE ||--o{ EVIDENCE_CUSTODY : custody_history

    CASES ||--o{ CASE_NOTES : has
    USERS ||--o{ CASE_NOTES : writes

    CASES ||--o{ CASE_DOCUMENTS : has
    USERS ||--o{ CASE_DOCUMENTS : uploads

    CASES ||--o{ CASE_TIMELINE : has
    USERS ||--o{ CASE_TIMELINE : acts

    CASES ||--o{ CASE_CRIMINALS : maps
    CRIMINALS ||--o{ CASE_CRIMINALS : maps

    ROLES {
      int role_id PK
      string role_name
      string permissions
    }

    DEPARTMENTS {
      int department_id PK
      string department_name
    }

    USERS {
      int user_id PK
      int role_id FK
      int department_id FK
      string username
      string email
      string first_name
      string last_name
      string badge_number
      bool is_active
    }

    CASES {
      int case_id PK
      string case_number
      int created_by FK
      int assigned_officer_id FK
      int department_id FK
      string title
      string case_type
      string case_status
      string case_priority
      string fir_number FK
    }

    FIR {
      int fir_id PK
      string fir_number
      int reported_by FK
      int verified_by FK
      int case_id FK
      string incident_type
      date incident_date
      string status
      bool is_verified
    }

    EVIDENCE {
      int evidence_id PK
      int case_id FK
      string evidence_type
      string status
      string barcode
    }

    EVIDENCE_CUSTODY {
      int log_id PK
      int evidence_id FK
      int from_officer_id FK
      int to_officer_id FK
      datetime transferred_at
    }

    CRIMINALS {
      int criminal_id PK
      string name
    }

    CASE_CRIMINALS {
      int id PK
      int case_id FK
      int criminal_id FK
      string role_in_case
      bool is_primary
    }

    CASE_NOTES {
      int note_id PK
      int case_id FK
      int officer_id FK
      string title
      string content
    }

    CASE_DOCUMENTS {
      int document_id PK
      int case_id FK
      int uploaded_by FK
      string file_name
      string file_path
    }

    CASE_TIMELINE {
      int timeline_id PK
      int case_id FK
      int officer_id FK
      string action_type
      string description
    }
```

## Notes

- This ERD is based on the current CRMS relational model in PostgreSQL.
- Some entities may evolve as API modules are expanded or refactored.
