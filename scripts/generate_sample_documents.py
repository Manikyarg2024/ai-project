from pathlib import Path


OUTPUT_DIR = Path("samples/documents")


DOCUMENTS = [
    # ---------------------------------------------------------
    # SHORT DOCUMENTS
    # ---------------------------------------------------------
    {
        "id": "doc_001",
        "filename": "doc_001.txt",
        "title": "Employee Onboarding",
        "category": "HR",
        "team": "People Operations",
        "content": (
            "Employee onboarding introduces new employees to the "
            "organization, required systems, policies, and team responsibilities."
        ),
    },
    {
        "id": "doc_002",
        "filename": "doc_002.txt",
        "title": "Leave Policy",
        "category": "HR",
        "team": "People Operations",
        "content": (
            "Employees should submit planned leave requests through "
            "the approved leave management process."
        ),
    },
    {
        "id": "doc_003",
        "filename": "doc_003.txt",
        "title": "IT Support",
        "category": "IT",
        "team": "IT Support",
        "content": (
            "Employees can contact the IT support team for approved "
            "hardware, software, and account-related assistance."
        ),
    },
    {
        "id": "doc_004",
        "filename": "doc_004.txt",
        "title": "Password Reset",
        "category": "Security",
        "team": "IT Support",
        "content": (
            "Password reset requests must be completed through the "
            "approved account recovery process."
        ),
    },
    {
        "id": "doc_005",
        "filename": "doc_005.txt",
        "title": "Expense Submission",
        "category": "Finance",
        "team": "Finance Operations",
        "content": (
            "Business expenses should be submitted with the required "
            "receipts and supporting information."
        ),
    },
    {
        "id": "doc_006",
        "filename": "doc_006.txt",
        "title": "Code Review",
        "category": "Engineering",
        "team": "Software Engineering",
        "content": (
            "Code changes should be reviewed by another developer "
            "before they are merged into the main development branch."
        ),
    },
    {
        "id": "doc_007",
        "filename": "doc_007.txt",
        "title": "Incident Reporting",
        "category": "Security",
        "team": "Security Operations",
        "content": (
            "Security incidents should be reported through the "
            "approved incident management process as soon as possible."
        ),
    },
    {
        "id": "doc_008",
        "filename": "doc_008.txt",
        "title": "Project Planning",
        "category": "Project Management",
        "team": "PMO",
        "content": (
            "Project plans should define objectives, milestones, "
            "responsibilities, risks, and expected delivery dates."
        ),
    },
    {
        "id": "doc_009",
        "filename": "doc_009.txt",
        "title": "Customer Support",
        "category": "Support",
        "team": "Customer Support",
        "content": (
            "Customer support requests should be categorized and "
            "assigned to the appropriate support queue."
        ),
    },
    {
        "id": "doc_010",
        "filename": "doc_010.txt",
        "title": "Vendor Management",
        "category": "Operations",
        "team": "Operations",
        "content": (
            "Vendor information should be maintained using approved "
            "supplier management procedures."
        ),
    },

    # ---------------------------------------------------------
    # LONG DOCUMENTS
    # ---------------------------------------------------------
    {
        "id": "doc_011",
        "filename": "doc_011.md",
        "title": "Software Development Guidelines",
        "category": "Engineering",
        "team": "Software Engineering",
        "content": """
# Software Development Guidelines

Software development activities should follow consistent engineering practices.

## Planning

Development work should begin with a clear understanding of the business requirement.
The team should identify the expected behavior, technical constraints, dependencies,
and acceptance criteria before implementation begins.

## Implementation

Developers should follow the coding standards used by the project.
Changes should be focused, readable, and easy to maintain. New functionality should
include appropriate automated tests whenever practical.

## Code Review

Every significant change should be reviewed before it is merged.
Reviewers should consider correctness, maintainability, security, performance,
and compatibility with existing functionality.

## Testing

Developers should run the relevant unit and integration tests before submitting
changes for review. Failed tests should be investigated rather than ignored.

## Documentation

Important technical decisions should be documented so that other team members
can understand the purpose and behavior of the implementation.

## Release Preparation

Before a release, the team should verify that required tests have passed,
configuration changes have been reviewed, and release notes contain the important
changes included in the release.

## Maintenance

After deployment, teams should monitor the application and address defects,
performance issues, and security findings through the normal engineering process.
""",
    },
    {
        "id": "doc_012",
        "filename": "doc_012.md",
        "title": "IT Service Management",
        "category": "IT",
        "team": "IT Operations",
        "content": """
# IT Service Management

IT service management provides a structured approach for handling technology-related
requests and incidents.

## Service Requests

Service requests include routine activities such as software access, hardware requests,
account changes, and approved configuration changes.

## Incident Management

Incidents should be recorded with enough information to understand the reported issue.
Support teams should categorize incidents, identify their impact, and assign an appropriate
priority.

## Escalation

Issues that cannot be resolved by the initial support team should be escalated according
to the documented escalation process. Escalation should include relevant troubleshooting
information and previous actions.

## Resolution

Once the issue has been resolved, the support record should contain a clear description
of the resolution. The requester should be informed when appropriate.

## Continuous Improvement

Support teams should periodically review recurring issues and identify opportunities
to improve documentation, monitoring, automation, or user guidance.
""",
    },
    {
        "id": "doc_013",
        "filename": "doc_013.md",
        "title": "Security Awareness",
        "category": "Security",
        "team": "Security Operations",
        "content": """
# Security Awareness Guidelines

Security awareness helps employees recognize common security risks and follow approved
protection practices.

## Account Security

Employees should protect account credentials and avoid sharing passwords with other users.
Multi-factor authentication should be used where it is supported by the organization.

## Phishing Awareness

Unexpected messages containing links, attachments, or requests for sensitive information
should be treated carefully. Employees should verify unusual requests through trusted channels.

## Device Security

Company-managed devices should use approved security controls and should not be modified
in ways that bypass organizational protections.

## Incident Reporting

Potential security incidents should be reported through the approved security reporting
process. Early reporting allows the security team to investigate and contain issues.

## Training

Security awareness training should be completed according to organizational requirements.
Employees should review updated guidance when security policies change.
""",
    },
    {
        "id": "doc_014",
        "filename": "doc_014.md",
        "title": "Project Management Process",
        "category": "Project Management",
        "team": "PMO",
        "content": """
# Project Management Process

Project management provides a structured way to plan, execute, monitor, and complete
organizational projects.

## Project Initiation

Projects should begin with clearly defined objectives, stakeholders, expected outcomes,
and high-level scope.

## Planning

The project team should identify milestones, dependencies, resources, risks, and
responsibilities. Planning information should be reviewed with relevant stakeholders.

## Execution

During execution, the project team tracks progress against the agreed plan. Changes
should be communicated to affected stakeholders.

## Risk Management

Risks should be identified early and monitored throughout the project lifecycle.
Each significant risk should have an owner and an appropriate response plan.

## Status Reporting

Project status reports should communicate progress, upcoming work, important risks,
issues, and decisions that require attention.

## Closure

A project should be formally closed after the expected deliverables have been completed
and outstanding actions have been addressed.
""",
    },
    {
        "id": "doc_015",
        "filename": "doc_015.md",
        "title": "Employee Performance Process",
        "category": "HR",
        "team": "People Operations",
        "content": """
# Employee Performance Process

The employee performance process supports regular communication about objectives,
progress, development, and feedback.

## Goal Setting

Employees and managers should establish clear objectives that align with team and
organizational priorities.

## Progress Reviews

Progress should be discussed regularly so that achievements, challenges, and changing
priorities can be identified early.

## Feedback

Managers and employees should exchange constructive feedback focused on observable
outcomes and opportunities for improvement.

## Development

Development needs can be addressed through training, mentoring, project assignments,
or other appropriate learning activities.

## Review Completion

Formal reviews should be completed according to the organization's review cycle.
Relevant outcomes should be documented for future reference.
""",
    },
    {
        "id": "doc_016",
        "filename": "doc_016.md",
        "title": "Expense Management Process",
        "category": "Finance",
        "team": "Finance Operations",
        "content": """
# Expense Management Process

The expense management process provides a consistent approach for recording and reviewing
business-related expenses.

## Expense Creation

Employees should record expenses using the approved expense management process and
provide accurate transaction information.

## Supporting Documents

Receipts and other required supporting documents should be attached when submitting
an expense claim.

## Manager Review

Expense claims should be reviewed by the appropriate manager before they are processed.

## Finance Review

Finance teams may review submitted claims for policy compliance, completeness, and
appropriate categorization.

## Reimbursement

Approved expenses are processed according to the organization's normal reimbursement
schedule.

## Corrections

If information is incomplete or incorrect, the expense may be returned to the employee
for correction before final processing.
""",
    },
    {
        "id": "doc_017",
        "filename": "doc_017.md",
        "title": "Customer Support Process",
        "category": "Support",
        "team": "Customer Support",
        "content": """
# Customer Support Process

The customer support process ensures that customer requests are recorded, categorized,
investigated, and resolved consistently.

## Request Intake

Support requests should be recorded with sufficient information to understand the
customer's question or reported problem.

## Categorization

Requests should be assigned to the appropriate category so that they can be routed
to the correct support team.

## Prioritization

Support teams should consider impact, urgency, and customer requirements when assigning
priority.

## Investigation

Support representatives should review available information and perform appropriate
troubleshooting before escalating an issue.

## Escalation

Complex or unresolved issues should be transferred to the appropriate specialist team
with relevant investigation details.

## Resolution

Resolved requests should include a clear explanation of the solution or next steps.
""",
    },
    {
        "id": "doc_018",
        "filename": "doc_018.md",
        "title": "Release Management",
        "category": "Engineering",
        "team": "Release Engineering",
        "content": """
# Release Management

Release management coordinates the preparation, validation, and deployment of software
changes.

## Release Planning

The release team should identify the changes included in a release, dependencies,
expected deployment activities, and responsible team members.

## Validation

Required automated tests and validation activities should be completed before deployment.

## Approval

Releases should receive the required approvals before production deployment.

## Deployment

Deployment activities should follow the approved release procedure and should be monitored
for unexpected behavior.

## Rollback

A rollback approach should be available for releases where recovery is required.

## Post-Release Review

After deployment, teams should review important results, incidents, and lessons learned.
""",
    },
    {
        "id": "doc_019",
        "filename": "doc_019.md",
        "title": "Procurement Process",
        "category": "Operations",
        "team": "Procurement",
        "content": """
# Procurement Process

The procurement process provides a structured approach for obtaining approved goods
and services.

## Requirement Identification

The requesting team should clearly describe the required product or service.

## Supplier Evaluation

Potential suppliers may be evaluated using criteria such as capability, cost,
quality, delivery expectations, and organizational requirements.

## Approval

Purchases should receive the appropriate approval before an order is placed.

## Purchase Order

Approved purchases should be recorded using the organization's purchasing process.

## Delivery

Received goods or services should be checked against the expected order.

## Record Keeping

Procurement records should be retained according to applicable organizational procedures.
""",
    },
    {
        "id": "doc_020",
        "filename": "doc_020.md",
        "title": "Business Continuity",
        "category": "Operations",
        "team": "Business Operations",
        "content": """
# Business Continuity Guidelines

Business continuity planning helps teams prepare for interruptions that may affect
important organizational activities.

## Critical Activities

Teams should identify activities that are important for continued business operations.

## Dependencies

Important technology, people, suppliers, and process dependencies should be documented.

## Recovery Planning

Teams should define appropriate recovery priorities and actions for significant disruptions.

## Communication

During a disruption, communication should follow the approved organizational process.
Relevant stakeholders should receive timely updates.

## Testing

Continuity procedures should be reviewed and tested periodically to identify gaps.

## Improvement

Lessons from tests and real incidents should be used to improve continuity plans.
""",
    },

    # ---------------------------------------------------------
    # STRUCTURED MARKDOWN DOCUMENTS
    # ---------------------------------------------------------
    {
        "id": "doc_021",
        "filename": "doc_021.md",
        "title": "Security Access Control",
        "category": "Security",
        "team": "Security Operations",
        "content": """
# Security Access Control

## Principle of Least Privilege

Users should receive only the access required to perform their assigned responsibilities.

## Access Requests

Access requests should include the required system, business justification, and appropriate
approval information.

## Access Review

Access permissions should be reviewed periodically to identify unnecessary or outdated access.

## Access Removal

Access should be removed when it is no longer required, including when responsibilities change.

## Audit Records

Important access activities should be recorded so that they can be reviewed when necessary.
""",
    },
    {
        "id": "doc_022",
        "filename": "doc_022.md",
        "title": "Git Development Workflow",
        "category": "Engineering",
        "team": "Software Engineering",
        "content": """
# Git Development Workflow

## Branch Creation

Developers should create a dedicated branch for a change instead of directly modifying
the main branch.

## Implementation

Changes should be kept focused on the intended task and should follow project conventions.

## Testing

Relevant tests should be executed before a branch is submitted for review.

## Pull Request

The pull request should describe the purpose of the change and provide enough information
for reviewers to understand the implementation.

## Review

Reviewers should examine correctness, maintainability, testing, and potential side effects.

## Merge

Changes should be merged only after the required checks and approvals have completed.
""",
    },
    {
        "id": "doc_023",
        "filename": "doc_023.md",
        "title": "Application Monitoring",
        "category": "IT",
        "team": "Platform Operations",
        "content": """
# Application Monitoring

## Monitoring Objectives

Monitoring should provide useful information about application health and important
operational conditions.

## Metrics

Teams should monitor relevant metrics such as availability, response time, resource
usage, and error rates.

## Logs

Application logs should contain useful information for troubleshooting without exposing
unapproved sensitive information.

## Alerts

Alerts should be configured for conditions that require investigation or action.

## Incident Investigation

Monitoring information should support troubleshooting and help teams identify the cause
and impact of operational issues.
""",
    },
    {
        "id": "doc_024",
        "filename": "doc_024.md",
        "title": "Data Handling Guidelines",
        "category": "Security",
        "team": "Data Governance",
        "content": """
# Data Handling Guidelines

## Data Classification

Information should be classified according to its business sensitivity and applicable
organizational requirements.

## Data Access

Access to information should be limited to authorized users with a valid business need.

## Data Storage

Data should be stored using approved organizational systems and appropriate controls.

## Data Sharing

Information should only be shared through approved channels with authorized recipients.

## Data Disposal

Information that is no longer required should be disposed of according to the applicable
retention and disposal procedures.
""",
    },
    {
        "id": "doc_025",
        "filename": "doc_025.md",
        "title": "Training Management",
        "category": "HR",
        "team": "Learning and Development",
        "content": """
# Training Management

## Training Needs

Teams should identify training needs based on role responsibilities, business priorities,
and identified skill gaps.

## Training Selection

Training activities should be selected based on relevance, quality, availability,
and organizational requirements.

## Enrollment

Employees should follow the approved enrollment process for assigned or optional training.

## Completion

Required training should be completed within the specified timeframe.

## Evaluation

Training outcomes may be reviewed through feedback, assessments, or observed improvements
in job performance.
""",
    },
    {
        "id": "doc_026",
        "filename": "doc_026.md",
        "title": "Change Management",
        "category": "IT",
        "team": "Platform Operations",
        "content": """
# Change Management

## Change Request

Changes should be documented with the reason for the change, expected impact, and
implementation information.

## Impact Assessment

The responsible team should identify dependencies, risks, and potential service impact.

## Approval

Changes should receive the required approval before implementation.

## Implementation

Approved changes should be implemented according to the planned procedure.

## Validation

The team should verify that the expected result was achieved after implementation.

## Review

Completed changes should be reviewed when appropriate to identify lessons and improvements.
""",
    },
    {
        "id": "doc_027",
        "filename": "doc_027.md",
        "title": "Quality Assurance",
        "category": "Engineering",
        "team": "Quality Engineering",
        "content": """
# Quality Assurance

## Test Planning

Testing should be planned based on the functionality, risks, and expected user behavior.

## Test Execution

Test cases should be executed in an appropriate environment and results should be recorded.

## Defect Reporting

Defects should include enough information for another team member to reproduce and investigate
the reported behavior.

## Regression Testing

Changes should be checked for unintended effects on existing functionality.

## Release Readiness

Required quality checks should be completed before a release is considered ready.
""",
    },
    {
        "id": "doc_028",
        "filename": "doc_028.md",
        "title": "Vendor Review",
        "category": "Operations",
        "team": "Vendor Management",
        "content": """
# Vendor Review

## Review Criteria

Vendor performance may be evaluated using service quality, reliability, responsiveness,
cost, and compliance with agreed requirements.

## Performance Monitoring

Relevant vendor performance information should be recorded throughout the engagement.

## Issue Management

Significant vendor issues should be documented and discussed with the responsible parties.

## Corrective Actions

When performance does not meet expectations, appropriate corrective actions should be agreed.

## Periodic Review

Important vendors should be reviewed periodically according to organizational requirements.
""",
    },
    {
        "id": "doc_029",
        "filename": "doc_029.md",
        "title": "Incident Response",
        "category": "Security",
        "team": "Security Operations",
        "content": """
# Incident Response

## Detection

Potential incidents may be identified through monitoring, reports, alerts, or other sources.

## Triage

The response team should assess the reported event and determine its priority and impact.

## Containment

Appropriate actions should be taken to limit the effect of a confirmed incident.

## Investigation

Relevant information should be collected and analyzed to understand what happened.

## Recovery

Affected services should be restored using approved recovery procedures.

## Lessons Learned

Important incidents should be reviewed so that controls and response procedures can be improved.
""",
    },
    {
        "id": "doc_030",
        "filename": "doc_030.md",
        "title": "Release Checklist",
        "category": "Engineering",
        "team": "Release Engineering",
        "content": """
# Release Checklist

## Code Readiness

Required implementation and code review activities should be completed.

## Test Readiness

Required automated and manual tests should be completed successfully.

## Configuration

Production configuration changes should be reviewed and approved.

## Deployment Plan

The deployment sequence, responsible team members, and validation steps should be documented.

## Rollback Plan

A tested rollback approach should be available when required.

## Post-Release Validation

The team should verify application health and expected functionality after deployment.
""",
    },
]


def write_documents() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for document in DOCUMENTS:
        header = (
            f"Document ID: {document['id']}\n"
            f"Title: {document['title']}\n"
            f"Category: {document['category']}\n"
            f"Team: {document['team']}\n\n"
        )

        content = header + document["content"].strip() + "\n"

        path = OUTPUT_DIR / document["filename"]
        path.write_text(content, encoding="utf-8")

    print(f"Generated {len(DOCUMENTS)} approved sample documents.")
    print(f"Output directory: {OUTPUT_DIR}")


if __name__ == "__main__":
    write_documents()