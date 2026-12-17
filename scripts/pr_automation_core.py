"""
Shared GitHub PR Automation Core for LabTrack.
Implements the 105-PR blueprint across Phases 1-14 for Developer 1 and Developer 2.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import List, Optional, Tuple


@dataclass(frozen=True)
class PRSpec:
    number: int
    phase: str
    branch: str
    commit_message: str
    pr_title: str

    @property
    def developer(self) -> int:
        return 1 if self.number % 2 == 1 else 2


PR_BLUEPRINT: List[PRSpec] = [
    # Phase 1 – Project foundation (PR-001 to PR-010)
    PRSpec(1, "Phase 1 – Project foundation", "chore/project-bootstrap", "chore: initialize LabTrack repository structure", "Initialize LabTrack project structure"),
    PRSpec(2, "Phase 1 – Project foundation", "chore/frontend-setup", "chore(frontend): configure React TypeScript and Vite", "Set up frontend application"),
    PRSpec(3, "Phase 1 – Project foundation", "chore/backend-setup", "chore(backend): initialize Django REST framework", "Set up backend application"),
    PRSpec(4, "Phase 1 – Project foundation", "chore/mysql-config", "chore(database): configure MySQL connection settings", "Configure MySQL integration"),
    PRSpec(5, "Phase 1 – Project foundation", "chore/environment-config", "chore(config): add environment variable management", "Add environment configuration"),
    PRSpec(6, "Phase 1 – Project foundation", "chore/docker-setup", "chore(devops): add Docker development environment", "Add Docker development setup"),
    PRSpec(7, "Phase 1 – Project foundation", "feat/shared-api-client", "feat(frontend): create reusable API client", "Introduce shared API service"),
    PRSpec(8, "Phase 1 – Project foundation", "feat/app-layout", "feat(ui): implement application shell and navigation", "Build application layout"),
    PRSpec(9, "Phase 1 – Project foundation", "ci/initial-workflows", "ci: add initial GitHub Actions workflows", "Introduce automated CI workflows"),
    PRSpec(10, "Phase 1 – Project foundation", "docs/architecture-overview", "docs: document initial system architecture", "Add architecture documentation"),

    # Phase 2 – Authentication and RBAC (PR-011 to PR-022)
    PRSpec(11, "Phase 2 – Authentication and RBAC", "feat/custom-user-model", "feat(auth): implement custom user model", "Introduce custom user management"),
    PRSpec(12, "Phase 2 – Authentication and RBAC", "feat/user-registration", "feat(auth): add controlled user registration", "Implement user registration"),
    PRSpec(13, "Phase 2 – Authentication and RBAC", "feat/jwt-authentication", "feat(auth): integrate JWT authentication", "Implement JWT authentication"),
    PRSpec(14, "Phase 2 – Authentication and RBAC", "feat/token-refresh", "feat(auth): implement refresh token rotation", "Add secure token refresh"),
    PRSpec(15, "Phase 2 – Authentication and RBAC", "feat/password-reset", "feat(auth): implement password reset workflow", "Add password recovery"),
    PRSpec(16, "Phase 2 – Authentication and RBAC", "feat/role-management", "feat(rbac): introduce role management models", "Implement role management"),
    PRSpec(17, "Phase 2 – Authentication and RBAC", "feat/permission-management", "feat(rbac): add granular permission definitions", "Implement permission management"),
    PRSpec(18, "Phase 2 – Authentication and RBAC", "feat/role-permission-mapping", "feat(rbac): connect roles with permissions", "Add role permission mapping"),
    PRSpec(19, "Phase 2 – Authentication and RBAC", "feat/protected-api", "feat(rbac): enforce permissions on protected APIs", "Secure backend API endpoints"),
    PRSpec(20, "Phase 2 – Authentication and RBAC", "feat/protected-routes", "feat(frontend): add role-based route guards", "Implement protected frontend routes"),
    PRSpec(21, "Phase 2 – Authentication and RBAC", "feat/user-session-management", "feat(auth): add session and account management", "Implement session management"),
    PRSpec(22, "Phase 2 – Authentication and RBAC", "test/rbac-security-tests", "test(rbac): cover unauthorized access and privilege escalation", "Add RBAC security tests"),

    # Phase 3 – Patient management (PR-023 to PR-030)
    PRSpec(23, "Phase 3 – Patient management", "feat/patient-models", "feat(patients): add patient database models", "Introduce patient data models"),
    PRSpec(24, "Phase 3 – Patient management", "feat/patient-registration", "feat(patients): implement patient registration API", "Implement patient registration"),
    PRSpec(25, "Phase 3 – Patient management", "feat/patient-profile", "feat(patients): add patient profile management", "Build patient profile management"),
    PRSpec(26, "Phase 3 – Patient management", "feat/patient-search", "feat(patients): implement patient search and filtering", "Add patient search functionality"),
    PRSpec(27, "Phase 3 – Patient management", "feat/patient-history", "feat(patients): display previous diagnostic history", "Implement patient diagnostic history"),
    PRSpec(28, "Phase 3 – Patient management", "feat/patient-validation", "feat(patients): validate patient details and duplicates", "Improve patient data validation"),
    PRSpec(29, "Phase 3 – Patient management", "feat/patient-ui", "feat(frontend): build patient management workspace", "Build patient management interface"),
    PRSpec(30, "Phase 3 – Patient management", "test/patient-api-tests", "test(patients): cover patient CRUD and access restrictions", "Add patient API tests"),

    # Phase 4 – Appointment management (PR-031 to PR-036)
    PRSpec(31, "Phase 4 – Appointment management", "feat/appointment-models", "feat(appointments): create appointment models", "Introduce appointment data models"),
    PRSpec(32, "Phase 4 – Appointment management", "feat/appointment-booking", "feat(appointments): implement appointment booking API", "Implement appointment booking"),
    PRSpec(33, "Phase 4 – Appointment management", "feat/appointment-calendar", "feat(appointments): add calendar and schedule views", "Build appointment calendar"),
    PRSpec(34, "Phase 4 – Appointment management", "feat/appointment-reschedule", "feat(appointments): support rescheduling and cancellation", "Add appointment modifications"),
    PRSpec(35, "Phase 4 – Appointment management", "feat/appointment-ui", "feat(frontend): implement appointment management pages", "Build appointment management interface"),
    PRSpec(36, "Phase 4 – Appointment management", "test/appointment-workflows", "test(appointments): cover booking and scheduling workflows", "Add appointment workflow tests"),

    # Phase 5 – Test catalog and orders (PR-037 to PR-044)
    PRSpec(37, "Phase 5 – Test catalog and orders", "feat/test-category-models", "feat(catalog): introduce diagnostic test categories", "Add diagnostic test categories"),
    PRSpec(38, "Phase 5 – Test catalog and orders", "feat/diagnostic-test-models", "feat(catalog): implement diagnostic test definitions", "Implement diagnostic test catalog"),
    PRSpec(39, "Phase 5 – Test catalog and orders", "feat/test-reference-ranges", "feat(catalog): support configurable reference ranges", "Add configurable reference ranges"),
    PRSpec(40, "Phase 5 – Test catalog and orders", "feat/test-packages", "feat(catalog): implement test packages and panels", "Support diagnostic test packages"),
    PRSpec(41, "Phase 5 – Test catalog and orders", "feat/test-order-creation", "feat(orders): implement diagnostic order creation", "Implement test order creation"),
    PRSpec(42, "Phase 5 – Test catalog and orders", "feat/test-order-status", "feat(orders): add order lifecycle management", "Implement test order lifecycle"),
    PRSpec(43, "Phase 5 – Test catalog and orders", "feat/test-catalog-ui", "feat(frontend): build diagnostic catalog interface", "Build diagnostic test catalog UI"),
    PRSpec(44, "Phase 5 – Test catalog and orders", "test/test-order-validation", "test(orders): validate test ordering business rules", "Add test ordering validation tests"),

    # Phase 6 – Billing and payments (PR-045 to PR-051)
    PRSpec(45, "Phase 6 – Billing and payments", "feat/invoice-models", "feat(billing): introduce invoice and invoice item models", "Implement invoice data models"),
    PRSpec(46, "Phase 6 – Billing and payments", "feat/invoice-generation", "feat(billing): generate invoices from diagnostic orders", "Implement automatic invoice generation"),
    PRSpec(47, "Phase 6 – Billing and payments", "feat/payment-recording", "feat(billing): support payment recording and methods", "Implement payment management"),
    PRSpec(48, "Phase 6 – Billing and payments", "feat/partial-payments", "feat(billing): handle partial payments and balances", "Add partial payment support"),
    PRSpec(49, "Phase 6 – Billing and payments", "feat/discount-management", "feat(billing): introduce authorized discounts and tax configuration", "Add billing adjustments"),
    PRSpec(50, "Phase 6 – Billing and payments", "feat/refund-management", "feat(billing): implement refund approval workflow", "Implement refund management"),
    PRSpec(51, "Phase 6 – Billing and payments", "feat/billing-dashboard", "feat(frontend): build billing and transaction workspace", "Build billing management interface"),

    # Phase 7 – Sample collection and tracking (PR-052 to PR-061)
    PRSpec(52, "Phase 7 – Sample collection and tracking", "feat/sample-models", "feat(samples): introduce specimen data models", "Implement sample management models"),
    PRSpec(53, "Phase 7 – Sample collection and tracking", "feat/collection-requests", "feat(samples): create sample collection requests", "Implement collection requests"),
    PRSpec(54, "Phase 7 – Sample collection and tracking", "feat/collector-assignment", "feat(samples): assign collection tasks to phlebotomists", "Add collector assignment"),
    PRSpec(55, "Phase 7 – Sample collection and tracking", "feat/barcode-generation", "feat(samples): generate unique barcode identifiers", "Implement barcode generation"),
    PRSpec(56, "Phase 7 – Sample collection and tracking", "feat/sample-label-printing", "feat(samples): add printable specimen labels", "Implement sample label printing"),
    PRSpec(57, "Phase 7 – Sample collection and tracking", "feat/sample-reception", "feat(samples): implement laboratory sample reception", "Implement laboratory sample reception"),
    PRSpec(58, "Phase 7 – Sample collection and tracking", "feat/sample-status-transitions", "feat(samples): validate specimen lifecycle transitions", "Add sample lifecycle validation"),
    PRSpec(59, "Phase 7 – Sample collection and tracking", "feat/sample-rejection", "feat(samples): implement rejection and recollection workflow", "Add sample rejection and recollection"),
    PRSpec(60, "Phase 7 – Sample collection and tracking", "feat/sample-tracking-ui", "feat(frontend): build sample tracking workspace", "Build sample tracking interface"),
    PRSpec(61, "Phase 7 – Sample collection and tracking", "test/sample-lifecycle-tests", "test(samples): cover collection and tracking lifecycle", "Add sample lifecycle tests"),

    # Phase 8 – Test allocation and technician workflow (PR-062 to PR-069)
    PRSpec(62, "Phase 8 – Test allocation and technician workflow", "feat/test-assignment-models", "feat(laboratory): introduce technician assignment models", "Add technician assignment models"),
    PRSpec(63, "Phase 8 – Test allocation and technician workflow", "feat/automatic-allocation", "feat(laboratory): implement rule-based test allocation", "Implement automatic test allocation"),
    PRSpec(64, "Phase 8 – Test allocation and technician workflow", "feat/manual-assignment", "feat(laboratory): support manual technician assignment", "Add manual test assignment"),
    PRSpec(65, "Phase 8 – Test allocation and technician workflow", "feat/workload-management", "feat(laboratory): calculate technician workloads", "Implement technician workload tracking"),
    PRSpec(66, "Phase 8 – Test allocation and technician workflow", "feat/technician-dashboard", "feat(frontend): create technician work queue", "Build technician workspace"),
    PRSpec(67, "Phase 8 – Test allocation and technician workflow", "feat/result-entry-interface", "feat(results): implement technician result entry forms", "Implement result entry interface"),
    PRSpec(68, "Phase 8 – Test allocation and technician workflow", "feat/processing-status", "feat(laboratory): track diagnostic processing status", "Add test processing status"),
    PRSpec(69, "Phase 8 – Test allocation and technician workflow", "test/technician-workflows", "test(laboratory): validate assignment and processing workflows", "Add technician workflow tests"),

    # Phase 9 – Equipment and inventory (PR-070 to PR-077)
    PRSpec(70, "Phase 9 – Equipment and inventory", "feat/equipment-models", "feat(equipment): introduce equipment management models", "Implement equipment management"),
    PRSpec(71, "Phase 9 – Equipment and inventory", "feat/equipment-maintenance", "feat(equipment): add maintenance scheduling", "Add equipment maintenance tracking"),
    PRSpec(72, "Phase 9 – Equipment and inventory", "feat/equipment-calibration", "feat(equipment): track calibration records", "Implement calibration management"),
    PRSpec(73, "Phase 9 – Equipment and inventory", "feat/inventory-models", "feat(inventory): introduce inventory and batch models", "Add inventory management models"),
    PRSpec(74, "Phase 9 – Equipment and inventory", "feat/supplier-management", "feat(inventory): implement supplier management", "Implement supplier management"),
    PRSpec(75, "Phase 9 – Equipment and inventory", "feat/stock-movements", "feat(inventory): track stock consumption and adjustments", "Implement stock movement tracking"),
    PRSpec(76, "Phase 9 – Equipment and inventory", "feat/expiry-alerts", "feat(inventory): add batch expiry and low-stock alerts", "Implement inventory alerts"),
    PRSpec(77, "Phase 9 – Equipment and inventory", "feat/inventory-ui", "feat(frontend): build equipment and inventory workspace", "Build equipment and inventory interface"),

    # Phase 10 – Quality control and results (PR-078 to PR-085)
    PRSpec(78, "Phase 10 – Quality control and results", "feat/qc-models", "feat(qc): introduce quality control data models", "Implement quality control models"),
    PRSpec(79, "Phase 10 – Quality control and results", "feat/qc-validation", "feat(qc): validate laboratory control observations", "Add QC validation rules"),
    PRSpec(80, "Phase 10 – Quality control and results", "feat/qc-failure-handling", "feat(qc): handle failed quality control checks", "Implement QC failure handling"),
    PRSpec(81, "Phase 10 – Quality control and results", "feat/result-models", "feat(results): introduce diagnostic result models", "Implement diagnostic result models"),
    PRSpec(82, "Phase 10 – Quality control and results", "feat/result-validation", "feat(results): validate numeric and qualitative results", "Add diagnostic result validation"),
    PRSpec(83, "Phase 10 – Quality control and results", "feat/abnormal-result-flags", "feat(results): identify abnormal and critical results", "Implement result flagging"),
    PRSpec(84, "Phase 10 – Quality control and results", "feat/result-versioning", "feat(results): maintain result revision history", "Add result version history"),
    PRSpec(85, "Phase 10 – Quality control and results", "test/results-and-qc", "test(results): cover result validation and QC workflows", "Add result and QC tests"),

    # Phase 11 – Reports and notifications (PR-086 to PR-093)
    PRSpec(86, "Phase 11 – Reports and notifications", "feat/result-review", "feat(reports): implement pathologist result review", "Implement result review workflow"),
    PRSpec(87, "Phase 11 – Reports and notifications", "feat/report-approval", "feat(reports): add controlled report approval process", "Implement report approval"),
    PRSpec(88, "Phase 11 – Reports and notifications", "feat/pdf-generation", "feat(reports): generate diagnostic PDF reports", "Implement PDF report generation"),
    PRSpec(89, "Phase 11 – Reports and notifications", "feat/report-verification", "feat(reports): add secure report verification codes", "Add report verification"),
    PRSpec(90, "Phase 11 – Reports and notifications", "feat/patient-report-access", "feat(patients): provide access to released reports", "Implement patient report access"),
    PRSpec(91, "Phase 11 – Reports and notifications", "feat/notification-service", "feat(notifications): implement notification service", "Implement notification infrastructure"),
    PRSpec(92, "Phase 11 – Reports and notifications", "feat/email-notifications", "feat(notifications): integrate email delivery", "Add email notifications"),
    PRSpec(93, "Phase 11 – Reports and notifications", "feat/in-app-notifications", "feat(notifications): implement in-app notification center", "Build notification center"),

    # Phase 12 – Analytics and audit (PR-094 to PR-098)
    PRSpec(94, "Phase 12 – Analytics and audit", "feat/admin-analytics", "feat(analytics): add laboratory operational metrics", "Implement laboratory analytics"),
    PRSpec(95, "Phase 12 – Analytics and audit", "feat/financial-analytics", "feat(analytics): introduce financial reporting metrics", "Add financial analytics"),
    PRSpec(96, "Phase 12 – Analytics and audit", "feat/role-dashboards", "feat(dashboard): personalize dashboards by user role", "Implement role-specific dashboards"),
    PRSpec(97, "Phase 12 – Analytics and audit", "feat/audit-logging", "feat(audit): record sensitive laboratory operations", "Implement audit logging"),
    PRSpec(98, "Phase 12 – Analytics and audit", "feat/audit-history-ui", "feat(frontend): add administrative audit history", "Build audit history interface"),

    # Phase 13 – Testing, security and CI (PR-099 to PR-103)
    PRSpec(99, "Phase 13 – Testing, security and CI", "test/backend-integration-suite", "test(backend): expand laboratory integration coverage", "Expand backend integration tests"),
    PRSpec(100, "Phase 13 – Testing, security and CI", "test/frontend-component-suite", "test(frontend): cover critical application components", "Expand frontend component tests"),
    PRSpec(101, "Phase 13 – Testing, security and CI", "test/end-to-end-workflows", "test(e2e): cover complete diagnostic laboratory workflows", "Add end-to-end laboratory tests"),
    PRSpec(102, "Phase 13 – Testing, security and CI", "security/api-hardening", "security: harden API validation and access controls", "Improve API security"),
    PRSpec(103, "Phase 13 – Testing, security and CI", "ci/coverage-and-quality-gates", "ci: enforce test coverage and quality checks", "Add CI quality gates"),

    # Phase 14 – Documentation and release (PR-104 to PR-105)
    PRSpec(104, "Phase 14 – Documentation and release", "docs/deployment-and-api-guide", "docs: complete API and deployment documentation", "Complete deployment and API documentation"),
    PRSpec(105, "Phase 14 – Documentation and release", "release/labtrack-v1", "chore(release): prepare LabTrack v1.0.0", "Prepare LabTrack v1.0.0 release"),
]


def _run_git(
    args: List[str],
    env: Optional[dict] = None,
    token: Optional[str] = None,
    check: bool = True,
) -> subprocess.CompletedProcess:
    cmd = ["git"]
    if token:
        basic = base64.b64encode(f"x-access-token:{token}".encode("utf-8")).decode("ascii")
        cmd.extend(["-c", f"http.extraheader=Authorization: Basic {basic}"])
    cmd.extend(args)

    merged_env = os.environ.copy()
    if env:
        merged_env.update(env)

    proc = subprocess.run(cmd, env=merged_env, capture_output=True, text=True)
    if check and proc.returncode != 0:
        err = proc.stderr.strip() or proc.stdout.strip()
        if token:
            err = err.replace(token, "***")
        raise RuntimeError(f"git {' '.join(args)} failed: {err}")
    return proc


def _detect_repo_slug(override: Optional[str]) -> Tuple[str, str]:
    if override:
        parts = override.strip().split("/")
        if len(parts) != 2:
            raise ValueError("--repo must be in 'owner/repo' format.")
        return parts[0], parts[1]

    proc = _run_git(["remote", "get-url", "origin"])
    remote_url = proc.stdout.strip()
    m = re.search(r"github\.com[:/]([^/]+)/([^/.]+?)(?:\.git)?$", remote_url)
    if not m:
        raise RuntimeError(f"Could not parse GitHub owner/repo from origin URL: {remote_url}")
    return m.group(1), m.group(2)


def _github_request(
    method: str,
    url: str,
    token: str,
    payload: Optional[dict] = None,
) -> Tuple[int, dict]:
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "LabTrack-PR-Automation",
    }
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    if data is not None:
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8")
            return resp.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8")
        try:
            body = json.loads(raw)
        except Exception:
            body = {"message": raw}
        return e.code, body


def _ensure_pr(
    owner: str,
    repo: str,
    token: str,
    spec: PRSpec,
    base_branch: str,
) -> int:
    create_url = f"https://api.github.com/repos/{owner}/{repo}/pulls"
    body_text = (
        f"### {spec.phase}\n\n"
        f"- **PR ID**: `PR-{spec.number:03d}`\n"
        f"- **Branch**: `{spec.branch}`\n"
        f"- **Commit**: `{spec.commit_message}`\n"
    )
    status_code, data = _github_request(
        "POST",
        create_url,
        token,
        {
            "title": spec.pr_title,
            "head": spec.branch,
            "base": base_branch,
            "body": body_text,
        },
    )
    if status_code in (200, 201):
        return int(data["number"])

    # If a PR already exists for this branch, look it up
    list_url = f"https://api.github.com/repos/{owner}/{repo}/pulls?head={owner}:{spec.branch}&state=open"
    l_code, l_data = _github_request("GET", list_url, token)
    if l_code == 200 and isinstance(l_data, list) and l_data:
        return int(l_data[0]["number"])

    raise RuntimeError(f"Failed to create/find PR-{spec.number:03d} ({status_code}): {data}")


def _merge_pr(
    owner: str,
    repo: str,
    token: str,
    pr_number: int,
    spec: PRSpec,
    merge_method: str,
) -> None:
    merge_url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}/merge"
    status_code, data = _github_request(
        "PUT",
        merge_url,
        token,
        {
            "commit_title": f"{spec.pr_title} (#{pr_number})",
            "merge_method": merge_method,
        },
    )
    if status_code not in (200, 201):
        raise RuntimeError(f"Failed to merge PR #{pr_number} ({status_code}): {data}")


def _delete_remote_branch(owner: str, repo: str, token: str, branch: str) -> None:
    ref_url = f"https://api.github.com/repos/{owner}/{repo}/git/refs/heads/{branch}"
    _github_request("DELETE", ref_url, token)


def run_developer_cli(developer_id: int) -> int:
    parser = argparse.ArgumentParser(description=f"LabTrack Developer {developer_id} PR Automation")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("list", help="List PRs assigned to this developer")

    run_all_p = subparsers.add_parser("run-all", help="Create commits, push branches, open and merge PRs")
    run_all_p.add_argument("--push", action="store_true", help="Push branches to origin")
    run_all_p.add_argument("--merge", action="store_true", help="Merge opened PRs via GitHub API")
    run_all_p.add_argument("--allow-empty", action="store_true", help="Allow empty commits when no diff exists")
    run_all_p.add_argument("--no-wait", action="store_true", help="Do not sleep between PR operations")
    run_all_p.add_argument("--base", default="main", help="Base branch name (default: main)")
    run_all_p.add_argument("--repo", default=None, help="GitHub repo slug (owner/repo)")
    run_all_p.add_argument("--merge-method", choices=["merge", "squash", "rebase"], default="merge")
    run_all_p.add_argument("--pr", type=int, default=None, help="Run only a specific PR number")
    run_all_p.add_argument("--start", type=int, default=1, help="Start PR number (inclusive)")
    run_all_p.add_argument("--end", type=int, default=105, help="End PR number (inclusive)")
    run_all_p.add_argument("--all-prs", action="store_true", help="Include all 105 PRs regardless of split")
    run_all_p.add_argument("--delete-branch", action="store_true", help="Delete remote branch after merge")
    run_all_p.add_argument("--dry-run", action="store_true", help="Print planned actions without executing")

    args = parser.parse_args()

    assigned = [p for p in PR_BLUEPRINT if p.developer == developer_id]

    if args.command == "list":
        print(f"Developer {developer_id} assigned PRs ({len(assigned)}):")
        for p in assigned:
            print(f"  PR-{p.number:03d} | {p.branch:36s} | {p.pr_title}")
        return 0

    name_var = f"DEV{developer_id}_GIT_NAME"
    email_var = f"DEV{developer_id}_GIT_EMAIL"
    token_var = f"DEVELOPER_{developer_id}_GITHUB_TOKEN"

    git_name = os.environ.get(name_var, "").strip()
    git_email = os.environ.get(email_var, "").strip()
    token = os.environ.get(token_var, "").strip()

    if not args.dry_run:
        if not git_name or not git_email:
            print(f"ERROR: Set {name_var} and {email_var} environment variables.", file=sys.stderr)
            return 1
        if (args.push or args.merge) and not token:
            print(f"ERROR: Set {token_var} environment variable for --push / --merge.", file=sys.stderr)
            return 1

    pool = PR_BLUEPRINT if args.all_prs else assigned
    if args.pr is not None:
        pool = [p for p in PR_BLUEPRINT if p.number == args.pr]
    else:
        pool = [p for p in pool if args.start <= p.number <= args.end]

    if not pool:
        print("No matching PRs found for the given filter.")
        return 0

    owner, repo = _detect_repo_slug(args.repo)
    print(f"Target repository: {owner}/{repo} | Base: {args.base} | PR count: {len(pool)}")

    if args.dry_run:
        for p in pool:
            print(f"[DRY-RUN] PR-{p.number:03d} | {p.branch} | {p.commit_message} -> '{p.pr_title}'")
        return 0

    dirty = _run_git(["status", "--porcelain"]).stdout.strip()
    if dirty:
        print("ERROR: Working tree has uncommitted changes. Commit or stash them before running.", file=sys.stderr)
        return 1

    author_env = {
        "GIT_AUTHOR_NAME": git_name,
        "GIT_AUTHOR_EMAIL": git_email,
        "GIT_COMMITTER_NAME": git_name,
        "GIT_COMMITTER_EMAIL": git_email,
    }

    # Sync base branch first if pushing
    _run_git(["checkout", args.base])
    if args.push:
        _run_git(["pull", "--ff-only", "origin", args.base], token=token, check=False)

    for idx, spec in enumerate(pool, start=1):
        print(f"[{idx}/{len(pool)}] PR-{spec.number:03d}: {spec.branch} -> {spec.pr_title}")
        _run_git(["checkout", "-B", spec.branch, args.base])

        commit_args = ["commit"]
        if args.allow_empty:
            commit_args.append("--allow-empty")
        commit_args.extend(["-m", spec.commit_message])
        _run_git(commit_args, env=author_env)

        if args.push:
            _run_git(["push", "-u", "origin", spec.branch, "--force-with-lease"], token=token)
            pr_num = _ensure_pr(owner, repo, token, spec, args.base)
            print(f"  Opened PR #{pr_num}")

            if args.merge:
                _merge_pr(owner, repo, token, pr_num, spec, args.merge_method)
                print(f"  Merged PR #{pr_num}")
                if args.delete_branch:
                    _delete_remote_branch(owner, repo, token, spec.branch)

        _run_git(["checkout", args.base])
        if args.push and args.merge:
            _run_git(["pull", "--ff-only", "origin", args.base], token=token)

        if not args.no_wait:
            time.sleep(1.0)

    print(f"Completed {len(pool)} PR(s) for Developer {developer_id}.")
    return 0
