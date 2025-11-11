import pytest
import json
from pendulum import DateTime
from requests.auth import HTTPBasicAuth
from actipyme import ApiClient


@pytest.fixture
def client():
    with open("secret") as fp:
        data = json.load(fp)

    url = data["url"]
    auth = HTTPBasicAuth(data["username"], data["password"])
    return ApiClient(url, auth)


def test_get_me(client: ApiClient):
    user = client.get_me()
    assert user is not None
    assert user.active
    assert user.first_name == "Maicol"


def test_customers(client: ApiClient):
    customers = client.get_customers(limit=10)
    assert customers.limit == 10
    cid = customers.items[0].uid
    customer = client.get_customer(cid)
    assert customer.name == customers.items[0].name
    commets = client.get_customer_comments(cid, limit=10)
    assert len(commets.items) >= 0


def test_departments(client: ApiClient):
    departments = client.get_departments(limit=10)
    assert len(departments.items) != 0
    did = departments.items[1].uid
    department = client.get_department_by_id(did)
    assert departments.items[1].name == department.name


def test_hooks(client: ApiClient):
    hooks = client.get_hooks()
    assert len(hooks) >= 0


def test_info(client: ApiClient):
    info = client.get_info()
    assert info.features.departments


def test_leavetime(client: ApiClient):
    date_from = DateTime.now("Europe/Rome").subtract(days=3)
    leavetime = client.get_leavetime(
        date_from=date_from,
        stop_after=5,
        include_referenced=["users"],
    )
    assert len(leavetime.data) <= 5
    assert leavetime.users is not None


def test_leave_types(client: ApiClient):
    leave_types = client.get_leavetypes(limit=5)
    assert len(leave_types.items) <= 5
    if len(leave_types.items) == 0:
        return
    leave_type = client.get_leavetype_by_id(leave_types.items[0].uid)
    assert leave_type.name == leave_types.items[0].name


def test_projects(client: ApiClient):
    projects = client.get_ptojects(limit=10)
    first_project = projects.items[0]
    comments = client.get_project_comments(
        first_project.uid,
        include_referenced=["users"],
    )
    if len(comments.items) > 0:
        assert comments.users is not None
    project = client.get_project_by_id(first_project.uid)
    assert project.name == first_project.name


def test_tasks(client: ApiClient):
    tasks = client.get_tasks(limit=10, sort="+name")
    task0 = tasks.items[0]
    task = client.get_task_by_id(task0.uid)
    assert task0.name == task.name
    comments = client.get_task_comments(task.uid)
    assert len(comments.items) >= 0


def test_timetrack(client: ApiClient):
    date_from = DateTime.now("Europe/Rome").subtract(days=3)
    timetrack = client.get_timetrack(date_from=date_from, stop_after=10)
    daytt = timetrack.data[0]
    user_id = daytt.user_id
    date = daytt.date
    task_record = daytt.records[0]
    task_id = task_record.task_id
    single_record = client.get_single_timetrack(user_id, date, task_id)
    assert single_record.time == task_record.time
