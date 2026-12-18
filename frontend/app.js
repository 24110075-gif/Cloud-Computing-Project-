let API_BASE_URL = "";
let selectedDoctor = null;
let selectedSlot = "";

const healthBadge = document.getElementById("healthBadge");
const apiEndpointLabel = document.getElementById("apiEndpointLabel");
const specialtyFilter = document.getElementById("specialtyFilter");
const doctorsList = document.getElementById("doctorsList");
const bookingDate = document.getElementById("bookingDate");
const loadSlotsBtn = document.getElementById("loadSlotsBtn");
const selectedDoctorInfo = document.getElementById("selectedDoctorInfo");
const slotsGrid = document.getElementById("slotsGrid");
const selectedSlotInput = document.getElementById("selectedSlotInput");
const bookingForm = document.getElementById("bookingForm");
const bookBtn = document.getElementById("bookBtn");
const bookingResult = document.getElementById("bookingResult");
const lookupId = document.getElementById("lookupId");
const lookupBtn = document.getElementById("lookupBtn");
const cancelBtn = document.getElementById("cancelBtn");
const lookupResult = document.getElementById("lookupResult");

function showAlert(el, ok, msg) {
  el.className = `alert ${ok ? "alert-ok" : "alert-err"}`;
  el.textContent = msg;
}

async function init() {
  bookingDate.value = new Date().toISOString().slice(0, 10);

  try {
    const cfgRes = await fetch("./config.json", { cache: "no-store" });
    const cfg = await cfgRes.json();
    API_BASE_URL = (cfg.apiUrl || "").replace(/\/+$/, "");
    apiEndpointLabel.textContent = API_BASE_URL;
  } catch (err) {
    healthBadge.className = "badge badge-err";
    healthBadge.textContent = "Missing config.json";
    return;
  }

  await checkHealth();
  await loadDoctors();
}

async function checkHealth() {
  try {
    const res = await fetch(`${API_BASE_URL}/health`);
    const data = await res.json();
    if (res.ok && data.status === "healthy") {
      healthBadge.className = "badge badge-ok";
      healthBadge.textContent = `API Healthy (${data.environment} | DDB: ${data.dynamodb})`;
    } else {
      healthBadge.className = "badge badge-err";
      healthBadge.textContent = `Unhealthy (${res.status})`;
    }
  } catch (err) {
    healthBadge.className = "badge badge-err";
    healthBadge.textContent = "API Unreachable";
  }
}

async function loadDoctors() {
  doctorsList.innerHTML = '<p class="muted">Đang tải danh sách bác sĩ...</p>';
  const sp = specialtyFilter.value;
  const query = sp ? `?specialty=${encodeURIComponent(sp)}` : "";

  try {
    const res = await fetch(`${API_BASE_URL}/doctors${query}`);
    const data = await res.json();
    const doctors = data.doctors || [];

    if (doctors.length === 0) {
      doctorsList.innerHTML = '<p class="muted">Không có bác sĩ nào (hãy chạy seed_data.py).</p>';
      return;
    }

    doctorsList.innerHTML = "";
    doctors.forEach((doc) => {
      const div = document.createElement("div");
      div.className = "doctor-item";
      if (selectedDoctor && selectedDoctor.doctorId === doc.doctorId) {
        div.classList.add("active");
      }
      div.innerHTML = `
        <strong>${doc.name}</strong> (${doc.doctorId})<br />
        <small class="muted">${doc.specialty} &bull; ${doc.workingHours}</small>
      `;
      div.addEventListener("click", () => {
        selectedDoctor = doc;
        document.querySelectorAll(".doctor-item").forEach((el) => el.classList.remove("active"));
        div.classList.add("active");
        selectedDoctorInfo.textContent = `Đang xem lịch của ${doc.name} ngày ${bookingDate.value}`;
        loadSlots();
      });
      doctorsList.appendChild(div);
    });

    if (!selectedDoctor && doctors.length > 0) {
      doctorsList.firstChild.click();
    }
  } catch (err) {
    doctorsList.innerHTML = `<p class="muted">Lỗi tải danh sách bác sĩ: ${err.message}</p>`;
  }
}

async function loadSlots() {
  if (!selectedDoctor) return;
  const dateVal = bookingDate.value;
  if (!dateVal) return;

  selectedSlot = "";
  selectedSlotInput.value = "";
  bookBtn.disabled = true;
  selectedDoctorInfo.textContent = `Đang xem lịch của ${selectedDoctor.name} ngày ${dateVal}`;
  slotsGrid.innerHTML = '<p class="muted">Đang tải khung giờ...</p>';

  try {
    const url = `${API_BASE_URL}/slots?doctorId=${encodeURIComponent(selectedDoctor.doctorId)}&date=${encodeURIComponent(dateVal)}`;
    const res = await fetch(url);
    const data = await res.json();
    const slots = data.slots || [];

    if (slots.length === 0) {
      slotsGrid.innerHTML = '<p class="muted">Chưa có khung giờ cho ngày này.</p>';
      return;
    }

    slotsGrid.innerHTML = "";
    slots.forEach((item) => {
      const btn = document.createElement("button");
      btn.type = "button";
      const isAvail = item.status === "AVAILABLE";
      btn.className = `slot-btn ${isAvail ? "slot-available" : "slot-booked"}`;
      btn.textContent = `${item.slot}\n${item.status}`;
      btn.disabled = !isAvail;

      if (isAvail) {
        btn.addEventListener("click", () => {
          selectedSlot = item.slot;
          selectedSlotInput.value = `${selectedDoctor.doctorId} | ${dateVal} | ${item.slot}`;
          bookBtn.disabled = false;
          document.querySelectorAll(".slot-available").forEach((b) => b.classList.remove("selected"));
          btn.classList.add("selected");
        });
      }
      slotsGrid.appendChild(btn);
    });
  } catch (err) {
    slotsGrid.innerHTML = `<p class="muted">Lỗi tải khung giờ: ${err.message}</p>`;
  }
}

bookingForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  if (!selectedDoctor || !selectedSlot) return;

  bookBtn.disabled = true;
  try {
    const res = await fetch(`${API_BASE_URL}/appointments`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        doctorId: selectedDoctor.doctorId,
        date: bookingDate.value,
        slot: selectedSlot,
        patientName: document.getElementById("patientName").value.trim(),
        patientPhone: document.getElementById("patientPhone").value.trim(),
      }),
    });
    const data = await res.json();

    if (res.status === 201) {
      showAlert(
        bookingResult,
        true,
        `Đặt lịch thành công (HTTP 201)!\nAppointment ID: ${data.appointmentId}\nTrạng thái: ${data.status}\n(Thông báo SNS đã được gửi)`
      );
      lookupId.value = data.appointmentId;
    } else {
      showAlert(
        bookingResult,
        false,
        `Không thể đặt lịch (HTTP ${res.status}): ${data.message || JSON.stringify(data)}`
      );
    }
    await loadSlots();
  } catch (err) {
    showAlert(bookingResult, false, `Lỗi kết nối API: ${err.message}`);
    bookBtn.disabled = false;
  }
});

lookupBtn.addEventListener("click", async () => {
  const id = lookupId.value.trim();
  if (!id) return;
  try {
    const res = await fetch(`${API_BASE_URL}/appointments/${encodeURIComponent(id)}`);
    const data = await res.json();
    if (res.ok) {
      showAlert(lookupResult, true, JSON.stringify(data.appointment, null, 2));
    } else {
      showAlert(lookupResult, false, `HTTP ${res.status}: ${data.message || "Not found"}`);
    }
  } catch (err) {
    showAlert(lookupResult, false, `Lỗi kết nối API: ${err.message}`);
  }
});

cancelBtn.addEventListener("click", async () => {
  const id = lookupId.value.trim();
  if (!id) return;
  try {
    const res = await fetch(`${API_BASE_URL}/appointments/${encodeURIComponent(id)}`, {
      method: "DELETE",
    });
    const data = await res.json();
    if (res.ok) {
      showAlert(
        lookupResult,
        true,
        `Đã hủy lịch thành công (HTTP ${res.status}): ${JSON.stringify(data)}`
      );
      await loadSlots();
    } else {
      showAlert(lookupResult, false, `HTTP ${res.status}: ${data.message || "Cannot cancel"}`);
    }
  } catch (err) {
    showAlert(lookupResult, false, `Lỗi kết nối API: ${err.message}`);
  }
});

specialtyFilter.addEventListener("change", loadDoctors);
loadSlotsBtn.addEventListener("click", loadSlots);
init();
