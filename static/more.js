const observer = new IntersectionObserver(entries => entries.filter(entry => entry.isIntersecting).forEach(entry => loadMore(entry.target)));

async function loadMore(link) {
  observer.unobserve(link);
  const page = new DOMParser().parseFromString(await (await fetch(link.href)).text(), "text/html");
  document.querySelector(".grid").append(...page.querySelector(".grid").children);
  const next = page.querySelector(".more");
  if (next) {
    link.replaceWith(next);
    observer.observe(next);
  } else {
    link.remove();
  }
}

document.querySelectorAll(".more").forEach(link => observer.observe(link));
