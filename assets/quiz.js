// Reusable quiz component.
// Usage: <div class="quiz" data-quiz="ID"></div>
//        <script type="application/json" id="ID">{ "questions": [ ... ] }</script>
//        <script src="../assets/quiz.js"></script>
// Question shape: { "stem": "...", "options": ["..",".."], "answer": 1, "feedback": ["why opt0", "why opt1", ...] }
(function () {
  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  }

  function render(container) {
    var data = JSON.parse(document.getElementById(container.dataset.quiz).textContent);
    var answered = 0, correct = 0, total = data.questions.length;
    var score = el("div", "quiz-score");

    data.questions.forEach(function (q, qi) {
      var box = el("div", "quiz-q");
      var stem = el("p", "stem");
      stem.appendChild(el("span", "qn", "Q" + (qi + 1)));
      stem.appendChild(document.createTextNode(q.stem));
      box.appendChild(stem);
      var fb = el("div", "quiz-feedback");
      fb.setAttribute("role", "status");
      fb.setAttribute("aria-atomic", "true");
      var locked = false;
      var buttons = q.options.map(function (opt, oi) {
        var b = el("button", "quiz-opt", opt);
        b.type = "button";
        b.addEventListener("click", function () {
          if (locked) return;
          locked = true;
          // Keep focus on the selected answer without leaving extra tab stops.
          buttons.forEach(function (x) {
            x.setAttribute("aria-disabled", "true");
            if (x !== b) x.tabIndex = -1;
          });
          var right = oi === q.answer;
          b.classList.add(right ? "correct" : "wrong");
          if (!right) buttons[q.answer].classList.add("correct");
          fb.className = "quiz-feedback " + (right ? "ok" : "bad");
          fb.textContent = (right ? "Correct. " : "Not quite. ") + (q.feedback[oi] || "") +
            (right ? "" : " " + (q.feedback[q.answer] || ""));
          answered++; if (right) correct++;
          if (answered === total) score.textContent = "Score: " + correct + " / " + total +
            (correct === total ? ". Solid." : ". Re-read the sections behind the misses, then try again tomorrow from memory.");
        });
        box.appendChild(b);
        return b;
      });
      box.appendChild(fb);
      container.appendChild(box);
    });
    container.appendChild(score);
  }

  document.querySelectorAll(".quiz[data-quiz]").forEach(render);
})();
