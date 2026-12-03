
const searchInput = document.getElementById("searchInput");
const result = document.getElementById("patientResult");

document.querySelectorAll('input[name="searchType"]').forEach(radio => {
    radio.addEventListener("change", () => {
        searchInput.value = "";
        searchInput.placeholder =
            radio.value === "patient"
            ? "Enter Patient ID"
            : "Aadhaar lookup is not enabled in this demo";
        result.textContent = "";
    });
});

async function searchPatient() {
    const type = document.querySelector(
        'input[name="searchType"]:checked'
    ).value;

    if (type === "aadhaar") {
        result.textContent =
            "Aadhaar verification requires an authorized provider " +
            "and patient consent. This demo does not process Aadhaar numbers.";
        return;
    }

    const id = searchInput.value.trim();

    if (!id) {
        result.textContent = "Please enter a Patient ID.";
        return;
    }

    result.textContent = "Searching...";

    try {
        const response = await fetch(
            "/api/patient/" + encodeURIComponent(id)
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error);
        }

        result.replaceChildren();

        const title = document.createElement("h3");
        title.textContent = data.name;

        const details = [
            "Patient ID: " + data.id,
            "Age: " + data.age,
            "Gender: " + data.gender,
            "Blood Group: " + data.blood,
            "Allergies: " + data.allergies,
            "Last Visit: " + data.last_visit
        ];

        result.appendChild(title);

        details.forEach(item => {
            const p = document.createElement("p");
            p.textContent = item;
            result.appendChild(p);
        });

    } catch (error) {
        result.textContent = error.message || "Something went wrong.";
    }
}
