
import { useState } from "react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";

async function apiRequest(path, token, options = {}) {
  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: {
      ...(options.body ? { "Content-Type": "application/json" } : {}),
      Authorization: `Bearer ${token}`,
      ...options.headers,
    },
  });

  const data =
    response.status === 204 ? null : await response.json();

  if (!response.ok) {
    throw new Error(
      typeof data?.detail === "string"
        ? data.detail
        : JSON.stringify(data?.detail || "Request failed")
    );
  }

  return data;
}

const emptyEmployee = {
  first_name: "",
  last_name: "",
  date_of_birth: "",
  email: "",
  phone_number: "",
  department_id: "",
  job_title: "",
  date_of_joining: "",
  manager_id: "",
  employment_status: "Active",
};

function App() {
  const [employeeId, setEmployeeId] = useState("");
  const [password, setPassword] = useState("");

  const [user, setUser] = useState(null);
  const [token, setToken] = useState("");

  const [leaveBalances, setLeaveBalances] = useState([]);
  const [myLeaves, setMyLeaves] = useState([]);
  const [teamLeaves, setTeamLeaves] = useState([]);
  const [allLeaves, setAllLeaves] = useState([]);
  const [hrBalances, setHrBalances] = useState([]);
  const [employees, setEmployees] = useState([]);

  const [leaveType, setLeaveType] = useState("Casual");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [reason, setReason] = useState("");

  const [employeeForm, setEmployeeForm] = useState(emptyEmployee);
  const [editingEmployeeId, setEditingEmployeeId] = useState(null);

  const [loading, setLoading] = useState(false);

  // EMPLOYEE DATA
  async function loadEmployeeData(authToken) {
    const [balances, leaves] = await Promise.all([
      apiRequest("/leaves/balance/my", authToken),
      apiRequest("/leaves/my", authToken),
    ]);

    setLeaveBalances(balances);
    setMyLeaves(leaves);

    if (balances.length > 0) {
      setLeaveType(balances[0].leave_type);
    }
  }

  // MANAGER DATA
  async function loadManagerData(authToken) {
    const leaves = await apiRequest("/leaves/team", authToken);
    setTeamLeaves(leaves);
  }

  // HR DATA
  async function loadHRData(authToken) {
    const [leaves, balances, employeeList] = await Promise.all([
      apiRequest("/leaves/hr/all", authToken),
      apiRequest("/leaves/hr/balances", authToken),
      apiRequest("/employees/", authToken),
    ]);

    setAllLeaves(leaves);
    setHrBalances(balances);
    setEmployees(employeeList);
  }

  // LOAD DATA BASED ON ROLE
  async function loadDashboardData(role, authToken) {
    if (role === "Employee") {
      await loadEmployeeData(authToken);
    } else if (role === "Manager") {
      await loadManagerData(authToken);
    } else if (role === "HR") {
      await loadHRData(authToken);
    }
  }

  // LOGIN
  async function handleLogin(event) {
    event.preventDefault();
    setLoading(true);

    try {
      const loginData = await apiRequest("/auth/login", "", {
        method: "POST",
        body: JSON.stringify({
          employee_id: Number(employeeId),
          password,
        }),
      });

      const authToken = loginData.access_token;

      const userData = await apiRequest("/auth/me", authToken);

      setToken(authToken);
      sessionStorage.setItem("access_token", authToken);

      await loadDashboardData(userData.role, authToken);

      setUser(userData);
    } catch (error) {
      console.error(error);
      alert(error.message || "Login failed");
      sessionStorage.removeItem("access_token");
    } finally {
      setLoading(false);
    }
  }

  // APPLY FOR LEAVE
  async function handleApplyLeave(event) {
    event.preventDefault();

    if (endDate < startDate) {
      alert("End date cannot be before start date.");
      return;
    }

    setLoading(true);

    try {
      await apiRequest("/leaves/apply", token, {
        method: "POST",
        body: JSON.stringify({
          leave_type: leaveType,
          start_date: startDate,
          end_date: endDate,
          reason,
        }),
      });

      alert("Leave request submitted successfully!");

      setStartDate("");
      setEndDate("");
      setReason("");

      await loadEmployeeData(token);
    } catch (error) {
      alert(error.message);
    } finally {
      setLoading(false);
    }
  }

  // MANAGER APPROVE / REJECT
  async function handleReview(leaveId, reviewStatus) {
    const confirmed = window.confirm(
      `Are you sure you want to ${reviewStatus.toLowerCase()} this leave request?`
    );

    if (!confirmed) return;

    setLoading(true);

    try {
      await apiRequest(`/leaves/${leaveId}/review`, token, {
        method: "PUT",
        body: JSON.stringify({
          status: reviewStatus,
        }),
      });

      alert(`Leave request ${reviewStatus.toLowerCase()} successfully!`);

      await loadManagerData(token);
    } catch (error) {
      alert(error.message);
    } finally {
      setLoading(false);
    }
  }

  // EMPLOYEE FORM INPUT
  function handleEmployeeInput(event) {
    const { name, value } = event.target;

    setEmployeeForm((previous) => ({
      ...previous,
      [name]: value,
    }));
  }

  // RESET EMPLOYEE FORM
  function resetEmployeeForm() {
    setEmployeeForm(emptyEmployee);
    setEditingEmployeeId(null);
  }

  // CREATE / UPDATE EMPLOYEE
  async function handleSaveEmployee(event) {
    event.preventDefault();
    setLoading(true);

    const payload = {
      ...employeeForm,
      phone_number: employeeForm.phone_number || null,
      department_id: employeeForm.department_id
        ? Number(employeeForm.department_id)
        : null,
      manager_id: employeeForm.manager_id
        ? Number(employeeForm.manager_id)
        : null,
    };

    try {
      if (editingEmployeeId) {
        await apiRequest(`/employees/${editingEmployeeId}`, token, {
          method: "PUT",
          body: JSON.stringify(payload),
        });

        alert("Employee updated successfully!");
      } else {
        await apiRequest("/employees/", token, {
          method: "POST",
          body: JSON.stringify(payload),
        });

        alert("Employee created successfully!");
      }

      resetEmployeeForm();
      await loadHRData(token);
    } catch (error) {
      alert(error.message);
    } finally {
      setLoading(false);
    }
  }

  // EDIT EMPLOYEE
  function handleEditEmployee(employee) {
    setEditingEmployeeId(employee.employee_id);

    setEmployeeForm({
      first_name: employee.first_name || "",
      last_name: employee.last_name || "",
      date_of_birth: employee.date_of_birth || "",
      email: employee.email || "",
      phone_number: employee.phone_number || "",
      department_id: employee.department_id ?? "",
      job_title: employee.job_title || "",
      date_of_joining: employee.date_of_joining || "",
      manager_id: employee.manager_id ?? "",
      employment_status: employee.employment_status || "Active",
    });

    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  // DEACTIVATE EMPLOYEE
  async function handleDeactivateEmployee(id) {
    const confirmed = window.confirm(
      "Are you sure you want to deactivate this employee?"
    );

    if (!confirmed) return;

    setLoading(true);

    try {
      await apiRequest(`/employees/${id}`, token, {
        method: "DELETE",
      });

      alert("Employee deactivated successfully!");

      await loadHRData(token);
    } catch (error) {
      alert(error.message);
    } finally {
      setLoading(false);
    }
  }

  // LOGOUT
  function handleLogout() {
    sessionStorage.removeItem("access_token");

    setToken("");
    setUser(null);

    setLeaveBalances([]);
    setMyLeaves([]);
    setTeamLeaves([]);
    setAllLeaves([]);
    setHrBalances([]);
    setEmployees([]);

    setEmployeeId("");
    setPassword("");

    resetEmployeeForm();

    setStartDate("");
    setEndDate("");
    setReason("");
    setLeaveType("Casual");
  }

  // STATUS LABEL
  function Status({ value }) {
    return (
      <span className={`status ${String(value).toLowerCase()}`}>
        {value}
      </span>
    );
  }

  // EMPLOYEE DASHBOARD
  if (user?.role === "Employee") {
    return (
      <div className="dashboard-container">
        <div className="dashboard-card">
          <header className="dashboard-header">
            <div>
              <h1>Employee Dashboard</h1>
              <p>Welcome, Employee {user.employee_id}</p>
            </div>
            <button className="logout-button" onClick={handleLogout}>
              Logout
            </button>
          </header>

          <section>
            <h2>My Profile</h2>
            <p>Employee ID: {user.employee_id}</p>
            <p>User ID: {user.user_id}</p>
            <p>Role: {user.role}</p>
          </section>

          <hr />

          <section>
            <h2>My Leave Balance</h2>

            <div className="balance-container">
              {leaveBalances.length > 0 ? (
                leaveBalances.map((balance) => (
                  <div className="balance-card" key={balance.leave_type}>
                    <h3>{balance.leave_type}</h3>
                    <p>Total: {balance.total_balance}</p>
                    <p>Used: {balance.used_days}</p>
                    <p>Remaining: {balance.remaining_days}</p>
                  </div>
                ))
              ) : (
                <p>No leave balances available.</p>
              )}
            </div>
          </section>

          <hr />

          <section>
            <h2>Apply for Leave</h2>

            <form className="leave-form" onSubmit={handleApplyLeave}>
              <label>Leave Type</label>
              <select
                value={leaveType}
                onChange={(event) => setLeaveType(event.target.value)}
                required
              >
                {leaveBalances.map((balance) => (
                  <option key={balance.leave_type} value={balance.leave_type}>
                    {balance.leave_type}
                  </option>
                ))}
              </select>

              <label>Start Date</label>
              <input
                type="date"
                value={startDate}
                onChange={(event) => setStartDate(event.target.value)}
                required
              />

              <label>End Date</label>
              <input
                type="date"
                min={startDate || undefined}
                value={endDate}
                onChange={(event) => setEndDate(event.target.value)}
                required
              />

              <label>Reason</label>
              <textarea
                value={reason}
                onChange={(event) => setReason(event.target.value)}
                maxLength={255}
                placeholder="Enter reason for leave"
                required
              />

              <button type="submit" disabled={loading || leaveBalances.length === 0}>
                {loading ? "Please wait..." : "Apply for Leave"}
              </button>
            </form>
          </section>

          <hr />

          <section>
            <h2>My Leave Requests</h2>

            <div className="table-container">
              <table>
                <thead>
                  <tr>
                    <th>Leave ID</th>
                    <th>Type</th>
                    <th>Start Date</th>
                    <th>End Date</th>
                    <th>Total Days</th>
                    <th>Reason</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {myLeaves.length > 0 ? myLeaves.map((leave) => (
                    <tr key={leave.leave_id}>
                      <td>{leave.leave_id}</td>
                      <td>{leave.leave_type}</td>
                      <td>{leave.start_date}</td>
                      <td>{leave.end_date}</td>
                      <td>{leave.total_days}</td>
                      <td>{leave.reason}</td>
                      <td><Status value={leave.status} /></td>
                    </tr>
                  )) : (
                    <tr><td colSpan="7">No leave requests found.</td></tr>
                  )}
                </tbody>
              </table>
            </div>
          </section>
        </div>
      </div>
    );
  }

  // MANAGER DASHBOARD
  if (user?.role === "Manager") {
    return (
      <div className="dashboard-container">
        <div className="dashboard-card">
          <header className="dashboard-header">
            <div>
              <h1>Manager Dashboard</h1>
              <p>Welcome, Manager {user.employee_id}</p>
            </div>
            <button className="logout-button" onClick={handleLogout}>
              Logout
            </button>
          </header>

          <section>
            <h2>Team Leave Requests</h2>
            <p>Review leave applications submitted by your team.</p>

            <div className="table-container">
              <table>
                <thead>
                  <tr>
                    <th>Leave ID</th>
                    <th>Employee ID</th>
                    <th>Leave Type</th>
                    <th>Start Date</th>
                    <th>End Date</th>
                    <th>Days</th>
                    <th>Reason</th>
                    <th>Status</th>
                    <th>Action</th>
                  </tr>
                </thead>
                <tbody>
                  {teamLeaves.length > 0 ? teamLeaves.map((leave) => (
                    <tr key={leave.leave_id}>
                      <td>{leave.leave_id}</td>
                      <td>{leave.employee_id}</td>
                      <td>{leave.leave_type}</td>
                      <td>{leave.start_date}</td>
                      <td>{leave.end_date}</td>
                      <td>{leave.total_days}</td>
                      <td>{leave.reason}</td>
                      <td><Status value={leave.status} /></td>
                      <td>
                        {leave.status === "Pending" ? (
                          <div className="action-buttons">
                            <button
                              className="approve-button"
                              disabled={loading}
                              onClick={() => handleReview(leave.leave_id, "Approved")}
                            >
                              Approve
                            </button>
                            <button
                              className="reject-button"
                              disabled={loading}
                              onClick={() => handleReview(leave.leave_id, "Rejected")}
                            >
                              Reject
                            </button>
                          </div>
                        ) : (
                          "Reviewed"
                        )}
                      </td>
                    </tr>
                  )) : (
                    <tr><td colSpan="9">No team leave requests found.</td></tr>
                  )}
                </tbody>
              </table>
            </div>
          </section>
        </div>
      </div>
    );
  }

  // HR DASHBOARD
  if (user?.role === "HR") {
    return (
      <div className="dashboard-container">
        <div className="dashboard-card">
          <header className="dashboard-header">
            <div>
              <h1>HR Dashboard</h1>
              <p>Welcome, HR {user.employee_id}</p>
            </div>
            <button className="logout-button" onClick={handleLogout}>
              Logout
            </button>
          </header>

          <hr />

          {/* EMPLOYEE FORM */}
          <section>
            <h2>{editingEmployeeId ? "Update Employee" : "Create Employee"}</h2>

            <form className="employee-form" onSubmit={handleSaveEmployee}>
              <label>First Name</label>
              <input name="first_name" value={employeeForm.first_name} onChange={handleEmployeeInput} required maxLength={50} />

              <label>Last Name</label>
              <input name="last_name" value={employeeForm.last_name} onChange={handleEmployeeInput} required maxLength={50} />

              <label>Date of Birth</label>
              <input type="date" name="date_of_birth" value={employeeForm.date_of_birth} onChange={handleEmployeeInput} required />

              <label>Email</label>
              <input type="email" name="email" value={employeeForm.email} onChange={handleEmployeeInput} required />

              <label>Phone Number</label>
              <input name="phone_number" value={employeeForm.phone_number} onChange={handleEmployeeInput} maxLength={15} />

              <label>Department ID</label>
              <input type="number" name="department_id" value={employeeForm.department_id} onChange={handleEmployeeInput} />

              <label>Job Title</label>
              <input name="job_title" value={employeeForm.job_title} onChange={handleEmployeeInput} required maxLength={100} />

              <label>Date of Joining</label>
              <input type="date" name="date_of_joining" value={employeeForm.date_of_joining} onChange={handleEmployeeInput} required />

              <label>Manager Employee ID</label>
              <input type="number" name="manager_id" value={employeeForm.manager_id} onChange={handleEmployeeInput} />

              <label>Employment Status</label>
              <select name="employment_status" value={employeeForm.employment_status} onChange={handleEmployeeInput}>
                <option value="Active">Active</option>
                <option value="Inactive">Inactive</option>
              </select>

              <div className="action-buttons">
                <button type="submit" disabled={loading}>
                  {loading ? "Saving..." : editingEmployeeId ? "Update Employee" : "Create Employee"}
                </button>

                {editingEmployeeId && (
                  <button type="button" className="secondary-button" onClick={resetEmployeeForm}>
                    Cancel Edit
                  </button>
                )}
              </div>
            </form>
          </section>

          <hr />

          {/* EMPLOYEE LIST */}
          <section>
            <h2>Employee Management</h2>

            <div className="table-container">
              <table>
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Department</th>
                    <th>Job Title</th>
                    <th>Manager ID</th>
                    <th>Status</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {employees.length > 0 ? employees.map((employee) => (
                    <tr key={employee.employee_id}>
                      <td>{employee.employee_id}</td>
                      <td>{employee.first_name} {employee.last_name}</td>
                      <td>{employee.email}</td>
                      <td>{employee.department_id ?? "-"}</td>
                      <td>{employee.job_title}</td>
                      <td>{employee.manager_id ?? "-"}</td>
                      <td>{employee.employment_status}</td>
                      <td>
                        <div className="action-buttons">
                          <button onClick={() => handleEditEmployee(employee)}>
                            Edit
                          </button>
                          {employee.employment_status !== "Inactive" && (
                            <button
                              className="reject-button"
                              disabled={loading}
                              onClick={() => handleDeactivateEmployee(employee.employee_id)}
                            >
                              Deactivate
                            </button>
                          )}
                        </div>
                      </td>
                    </tr>
                  )) : (
                    <tr><td colSpan="8">No employees found.</td></tr>
                  )}
                </tbody>
              </table>
            </div>
          </section>

          <hr />

          {/* HR ALL LEAVE REQUESTS */}
          <section>
            <h2>All Leave Requests</h2>

            <div className="table-container">
              <table>
                <thead>
                  <tr>
                    <th>Leave ID</th>
                    <th>Employee ID</th>
                    <th>Leave Type</th>
                    <th>Start Date</th>
                    <th>End Date</th>
                    <th>Total Days</th>
                    <th>Reason</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {allLeaves.length > 0 ? allLeaves.map((leave) => (
                    <tr key={leave.leave_id}>
                      <td>{leave.leave_id}</td>
                      <td>{leave.employee_id}</td>
                      <td>{leave.leave_type}</td>
                      <td>{leave.start_date}</td>
                      <td>{leave.end_date}</td>
                      <td>{leave.total_days}</td>
                      <td>{leave.reason}</td>
                      <td><Status value={leave.status} /></td>
                    </tr>
                  )) : (
                    <tr><td colSpan="8">No leave requests found.</td></tr>
                  )}
                </tbody>
              </table>
            </div>
          </section>

          <hr />

          {/* HR LEAVE BALANCES */}
          <section>
            <h2>Employee Leave Balances</h2>

            <div className="table-container">
              <table>
                <thead>
                  <tr>
                    <th>Employee ID</th>
                    <th>Leave Type</th>
                    <th>Total</th>
                    <th>Used</th>
                    <th>Remaining</th>
                  </tr>
                </thead>
                <tbody>
                  {hrBalances.length > 0 ? hrBalances.map((balance, index) => (
                    <tr key={`${balance.employee_id}-${balance.leave_type}-${index}`}>
                      <td>{balance.employee_id}</td>
                      <td>{balance.leave_type}</td>
                      <td>{balance.total_balance}</td>
                      <td>{balance.used_days}</td>
                      <td>{balance.remaining_days}</td>
                    </tr>
                  )) : (
                    <tr><td colSpan="5">No leave balances found.</td></tr>
                  )}
                </tbody>
              </table>
            </div>
          </section>
        </div>
      </div>
    );
  }

  // LOGIN PAGE
  return (
    <div className="login-container">
      <div className="login-card">
        <h1>Employee Leave Management</h1>
        <h2>Login</h2>

        <form onSubmit={handleLogin}>
          <label>Employee ID</label>
          <input
            type="number"
            value={employeeId}
            onChange={(event) => setEmployeeId(event.target.value)}
            placeholder="Enter Employee ID"
            required
          />

          <label>Password</label>
          <input
            type="password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            placeholder="Enter Password"
            required
          />

          <button type="submit" disabled={loading}>
            {loading ? "Logging in..." : "Login"}
          </button>
        </form>
      </div>
    </div>
  );
}

export default App;
