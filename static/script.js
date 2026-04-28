document.getElementById('chat-form').addEventListener('submit', async function(e) {
    e.preventDefault();
    const queryInput = document.getElementById('query');
    const query = queryInput.value.trim();
    if (!query) return;

    // Показати завантаження
    document.getElementById('loader').style.display = 'block';
    addMessage('user', query);
    queryInput.value = '';

    const formData = new FormData();
    formData.append('query', query);

    try {
        const response = await fetch('/ask', {
            method: 'POST',
            body: formData
        });
        const data = await response.json();
        if (data.error) {
            addMessage('bot', '❌ ' + data.error);
        } else {
            addMessage('bot', data.answer);
        }
    } catch (error) {
        addMessage('bot', '❌ Помилка з’єднання. Перевірте, чи запущено сервер.');
    } finally {
        document.getElementById('loader').style.display = 'none';
    }
});

document.getElementById('clear-btn').addEventListener('click', async function() {
    await fetch('/clear');
    document.getElementById('chat-box').innerHTML = '';
});

function addMessage(role, text) {
    const chatBox = document.getElementById('chat-box');
    const div = document.createElement('div');
    div.className = 'message ' + role;
    div.innerHTML = `<strong>${role === 'user' ? 'Ви' : 'Кінь-Правдоруб'}:</strong><p>${text}</p>`;
    chatBox.appendChild(div);
    chatBox.scrollTop = chatBox.scrollHeight;
}