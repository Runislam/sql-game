function scrollToForm() {
    const formBlock = document.getElementById("level-container");
    formBlock.scrollIntoView({ behavior: "smooth" });
    history.replaceState(null, null, ' ');
}

// Инициализация при загрузке
document.addEventListener("DOMContentLoaded", function () {
    let stepCounter = 1;

    function handleForm(form) {
        const resultDiv = form.parentElement.querySelector(".results");

        form.addEventListener("submit", function (e) {
            e.preventDefault();

            const formData = new FormData(form);

            fetch("/run_query", {
                method: "POST",
                body: formData
            })
            .then(res => res.text())
            .then(html => {
                resultDiv.innerHTML = html;
            })
            .catch(err => {
                resultDiv.innerHTML = `<div class="text-danger">Ошибка запроса: ${err}</div>`;
            });
        });

        form.addEventListener("reset", function () {
            resultDiv.innerHTML = "";
        });
    }

    // Обрабатываем первый шаг
    const firstForm = document.querySelector(".sql-form");
    handleForm(firstForm);

    // Добавить новый шаг
    document.getElementById("add-step-btn").addEventListener("click", function () {
        stepCounter++;

        const container = document.getElementById("level-container");

        const newStep = document.createElement("div");
        newStep.classList.add("step-block", "mt-5");

        newStep.innerHTML = `
            <h2>Шаг ${stepCounter}</h2>
            <form class="sql-form">
                <div class="mb-3">
                    <label class="form-label">SQL-запрос:</label>
                    <textarea class="form-control" name="query" rows="6" placeholder="SELECT * FROM ..."></textarea>
                </div>
                <button type="submit" class="btn btn-success">Выполнить</button>
                <button type="reset" class="btn btn-secondary">Сбросить</button>
            </form>
            <div class="results mt-4"></div>
        `;

        container.appendChild(newStep);

        // Обработать новую форму
        const newForm = newStep.querySelector("form");
        handleForm(newForm);

        // Прокрутка к новому шагу
        newStep.scrollIntoView({ behavior: "smooth" });
    });
});
