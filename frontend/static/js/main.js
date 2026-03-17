﻿const state = {
  query: "",
  genre: "",
  minRating: 0,
  yearRange: "all",
  offset: 0,
  nResults: 12,
  industry: "hollywood",
  lastResults: [],
  lastMovieById: new Map(),
  modalMovie: null,
  cache: new Map(),
  backgrounds: [
    "/static/images/background1.jpg",
    "/static/images/background2.jpg",
  ],
};

const yearRanges = {
  all: { year_min: 1900, year_max: 2100 },
  classic: { year_min: 1900, year_max: 1999 },
  "2000s": { year_min: 2000, year_max: 2009 },
  "2010s": { year_min: 2010, year_max: 2019 },
  "2020s": { year_min: 2020, year_max: 2100 },
};

const fallbackPoster = "https://via.placeholder.com/300x450?text=Movie";
const modal = new bootstrap.Modal(document.getElementById("movieModal"));

const elements = {
  searchForm: document.getElementById("searchForm"),
  queryInput: document.getElementById("queryInput"),
  genreSelect: document.getElementById("genreSelect"),
  yearRangeSelect: document.getElementById("yearRangeSelect"),
  ratingSelect: document.getElementById("ratingSelect"),
  industryInputs: document.querySelectorAll('input[name="industry"]'),
  searchStatus: document.getElementById("searchStatus"),
  resultsGrid: document.getElementById("resultsGrid"),
  recommendedRow: document.getElementById("recommendedRow"),
  trendingRow: document.getElementById("trendingRow"),
  sciFiRow: document.getElementById("sciFiRow"),
  topRatedRow: document.getElementById("topRatedRow"),
  emptyState: document.getElementById("emptyState"),
  loadMoreBtn: document.getElementById("loadMoreBtn"),
  heroBackdrop: document.getElementById("heroBackdrop"),
  modalContent: document.getElementById("modalContent"),
  similarRow: document.getElementById("similarRow"),
  showSimilarBtn: document.getElementById("showSimilarBtn"),
  chatToggle: document.getElementById("chatToggle"),
  chatWidget: document.getElementById("chatWidget"),
  chatClose: document.getElementById("chatClose"),
  chatMessages: document.getElementById("chatMessages"),
  chatTyping: document.getElementById("chatTyping"),
  chatForm: document.getElementById("chatForm"),
  chatInput: document.getElementById("chatInput"),
};

function debounce(fn, delay = 400) {
  let timer;
  return (...args) => {
    window.clearTimeout(timer);
    timer = window.setTimeout(() => fn(...args), delay);
  };
}

function escapeHtml(value = "") {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function cacheKey(url, payload) {
  return `${url}:${JSON.stringify(payload)}`;
}

async function postJson(url, payload) {
  const key = cacheKey(url, payload);
  if (state.cache.has(key)) {
    return state.cache.get(key);
  }

  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.error || `Request failed: ${response.status}`);
  }

  const data = await response.json();
  state.cache.set(key, data);
  return data;
}

function getSelectedIndustry() {
  const selected = Array.from(elements.industryInputs).find((input) => input.checked);
  return selected ? selected.value : "hollywood";
}

function rememberMovies(movies, industry = state.industry) {
  movies.forEach((movie) => {
    if (movie && movie.id) {
      state.lastMovieById.set(movie.id, { ...movie, industry: movie.industry || industry });
    }
  });
}

function ratingLabel(rating) {
  return `${Number(rating || 0).toFixed(1)}/10`;
}

function getFilters() {
  const range = yearRanges[elements.yearRangeSelect.value] || yearRanges.all;
  return {
    query: elements.queryInput.value.trim(),
    industry: state.industry,
    genres: elements.genreSelect.value ? [elements.genreSelect.value] : [],
    min_rating: Number(elements.ratingSelect.value || 0),
    year_min: range.year_min,
    year_max: range.year_max,
    n_results: state.nResults,
    offset: state.offset,
  };
}

function cardMarkup(movie, compact = false) {
  const metadata = movie.metadata || {};
  const genres = (metadata.genre || []).slice(0, compact ? 2 : 3);
  const posterUrl = metadata.poster_url && metadata.poster_url.trim() ? metadata.poster_url : fallbackPoster;
  const explanation = movie.explanation || "Recommended because the semantic profile is close to your search.";

  return `
    <article class="movie-card ${compact ? "similar-card" : ""}" data-movie-id="${escapeHtml(movie.id)}">
      <div class="poster-shell">
        <img src="${posterUrl}" alt="${escapeHtml(metadata.title || "Movie poster")}" loading="lazy" onerror="this.src='${fallbackPoster}'">
        <span class="match-badge">${escapeHtml(String(movie.match_score ?? 0))}% match</span>
        <div class="poster-overlay">
          <div class="overlay-content">
            <div class="overlay-actions">
              <button class="btn btn-sm btn-light" type="button" data-action="open-modal">More</button>
              <button class="btn btn-sm btn-outline-light" type="button" data-action="show-similar">Similar</button>
            </div>
            <p class="overlay-text">${escapeHtml(explanation)}</p>
          </div>
        </div>
      </div>
      <div class="movie-card-body">
        <h3 class="movie-title">${escapeHtml(metadata.title || "Untitled")}</h3>
        <div class="movie-meta">
          <span>${escapeHtml(String(metadata.year || ""))}</span>
          <span>${escapeHtml(ratingLabel(metadata.rating))}</span>
        </div>
        <div class="genre-badges">
          ${genres.map((genre) => `<span class="genre-badge">${escapeHtml(genre)}</span>`).join("")}
        </div>
      </div>
    </article>
  `;
}

function renderCards(target, movies, compact = false, industry = state.industry) {
  rememberMovies(movies, industry);
  target.innerHTML = movies.map((movie) => cardMarkup(movie, compact)).join("");
}

function skeletonMarkup(count = 6) {
  return Array.from({ length: count }, () => `
    <article class="movie-card skeleton-card">
      <div class="poster-shell"></div>
      <div class="movie-card-body">
        <div class="skeleton-line skeleton-title"></div>
        <div class="skeleton-line skeleton-meta"></div>
        <div class="skeleton-line skeleton-meta short"></div>
      </div>
    </article>
  `).join("");
}

function setLoading(message, target = elements.resultsGrid, count = 6) {
  elements.searchStatus.innerHTML = `<span class="loader-pill">${escapeHtml(message)}</span>`;
  if (target) {
    target.innerHTML = skeletonMarkup(count);
  }
}

function clearLoading(message = "") {
  elements.searchStatus.textContent = message;
}

async function searchMovies({ append = false } = {}) {
  const payload = getFilters();
  state.query = payload.query;
  state.genre = payload.genres[0] || "";
  state.minRating = payload.min_rating;
  state.yearRange = elements.yearRangeSelect.value;

  if (!append) {
    setLoading(`Searching ${state.industry} movies...`);
  } else {
    clearLoading("Loading more movies...");
  }

  try {
    const data = await postJson("/api/search", payload);
    const movies = data.results || [];
    state.lastResults = append ? state.lastResults.concat(movies) : movies;
    renderCards(elements.resultsGrid, state.lastResults, false, data.industry || state.industry);
    elements.emptyState.classList.toggle("d-none", state.lastResults.length > 0);

    const shown = state.lastResults.length;
    clearLoading(`Showing ${shown} result${shown === 1 ? "" : "s"} from ${data.collection_name || `${state.industry} movies`}.`);
    elements.loadMoreBtn.classList.toggle("d-none", !(shown < (data.total_estimate || 0) || movies.length === state.nResults));
  } catch (error) {
    clearLoading(error.message || "Search failed.");
    elements.resultsGrid.innerHTML = "";
    console.error(error);
  }
}

async function loadCuratedRows() {
  const rowConfigs = [
    {
      element: elements.recommendedRow,
      payload: { query: "emotional sci-fi adventure with heart", industry: state.industry, n_results: 6, offset: 0, genres: [], min_rating: 0, year_min: 1900, year_max: 2100 },
    },
    {
      element: elements.trendingRow,
      payload: { query: "thrilling action mystery with urgency", industry: state.industry, n_results: 6, offset: 0, genres: [], min_rating: 7, year_min: 1900, year_max: 2100 },
    },
    {
      element: elements.sciFiRow,
      payload: { query: "space future mind bending science fiction", industry: state.industry, n_results: 6, offset: 0, genres: ["Sci-Fi"], min_rating: 7, year_min: 1900, year_max: 2100 },
    },
    {
      element: elements.topRatedRow,
      payload: { query: "critically acclaimed masterpieces", industry: state.industry, n_results: 6, offset: 0, genres: [], min_rating: 8, year_min: 1900, year_max: 2100 },
    },
  ];

  rowConfigs.forEach(({ element }) => {
    element.innerHTML = skeletonMarkup(4);
  });

  await Promise.all(rowConfigs.map(async ({ element, payload }) => {
    try {
      const data = await postJson("/api/search", payload);
      renderCards(element, data.results || [], false, data.industry || state.industry);
    } catch (error) {
      element.innerHTML = '<div class="empty-state compact">Unable to load this lane right now.</div>';
      console.error(error);
    }
  }));
}

async function openMovieModal(movieId, query = state.query) {
  const movie = state.lastMovieById.get(movieId);
  if (!movie) {
    return;
  }

  state.modalMovie = movie;
  const metadata = movie.metadata || {};
  const posterUrl = metadata.poster_url && metadata.poster_url.trim() ? metadata.poster_url : fallbackPoster;
  const industry = movie.industry || state.industry;

  let explanation = movie.explanation;
  try {
    const explainData = await postJson("/api/explain", { query, id: movieId, industry });
    explanation = explainData.explanation || explanation;
  } catch (error) {
    console.error(error);
  }

  elements.modalContent.innerHTML = `
    <div class="modal-poster">
      <img src="${posterUrl}" alt="${escapeHtml(metadata.title || "Movie poster")}" onerror="this.src='${fallbackPoster}'">
    </div>
    <div>
      <div class="d-flex flex-wrap gap-2 align-items-center mb-2">
        <span class="genre-badge">${escapeHtml(String(movie.match_score || 0))}% match</span>
        <span class="genre-badge">${escapeHtml(String(metadata.year || ""))}</span>
        <span class="genre-badge">${escapeHtml(ratingLabel(metadata.rating))}</span>
        <span class="genre-badge text-capitalize">${escapeHtml(industry)}</span>
      </div>
      <h3 class="display-6 fw-bold">${escapeHtml(metadata.title || "Untitled")}</h3>
      <p class="text-secondary mb-3">${(metadata.genre || []).map(escapeHtml).join(" • ")}</p>
      <p class="modal-description">${escapeHtml(metadata.description || movie.document || "")}</p>
      <div class="mt-3">
        <p class="mb-1"><strong>Director:</strong> ${escapeHtml(metadata.director || "Unknown")}</p>
        <p class="mb-1"><strong>Cast:</strong> ${escapeHtml((metadata.cast || []).join(", ") || "Unknown")}</p>
        <p class="mb-1"><strong>Keywords:</strong> ${escapeHtml((metadata.keywords || []).join(", ") || "None")}</p>
        <p class="mb-1"><strong>Recommended because:</strong> ${escapeHtml(explanation || "")}</p>
      </div>
    </div>
  `;

  elements.similarRow.innerHTML = "";
  modal.show();
}

async function showSimilar(movieId) {
  const movie = state.lastMovieById.get(movieId);
  const industry = movie?.industry || state.industry;
  elements.similarRow.innerHTML = skeletonMarkup(3);

  try {
    const data = await postJson("/api/similar", { id: movieId, n_results: 4, industry });
    renderCards(elements.similarRow, data.results || [], true, data.industry || industry);
  } catch (error) {
    elements.similarRow.innerHTML = '<div class="empty-state compact">Unable to load similar movies.</div>';
    console.error(error);
  }
}

function handleCardAction(event) {
  const actionButton = event.target.closest("[data-action]");
  if (!actionButton) {
    return;
  }

  const card = event.target.closest(".movie-card");
  if (!card) {
    return;
  }

  const movieId = card.dataset.movieId;
  const action = actionButton.dataset.action;

  if (action === "open-modal") {
    openMovieModal(movieId);
  }

  if (action === "show-similar") {
    openMovieModal(movieId).then(() => showSimilar(movieId));
  }
}

function addChatMessage(role, text, movies = []) {
  const wrapper = document.createElement("div");
  wrapper.className = `chat-message ${role}`;
  wrapper.innerHTML = `<div class="chat-bubble">${escapeHtml(text)}</div>`;

  if (movies.length) {
    const suggestions = document.createElement("div");
    suggestions.className = "chat-suggestions";
    suggestions.innerHTML = movies.slice(0, 4).map((movie) => `
      <button class="chat-suggestion" type="button" data-movie-id="${escapeHtml(movie.id)}">${escapeHtml(movie.metadata?.title || movie.id)}</button>
    `).join("");
    wrapper.appendChild(suggestions);
    rememberMovies(movies, state.industry);
  }

  elements.chatMessages.appendChild(wrapper);
  elements.chatMessages.scrollTop = elements.chatMessages.scrollHeight;
}

async function sendChatMessage(message) {
  addChatMessage("user", message);
  elements.chatTyping.classList.remove("d-none");

  try {
    const data = await postJson("/api/chat", { message, industry: state.industry });
    addChatMessage("assistant", data.reply || "I do not know from the current dataset.", data.movies || []);
  } catch (error) {
    addChatMessage("assistant", error.message || "Something went wrong while talking to Goku.");
    console.error(error);
  } finally {
    elements.chatTyping.classList.add("d-none");
  }
}

function toggleChat(forceOpen = false) {
  const shouldOpen = forceOpen || elements.chatWidget.classList.contains("d-none");
  elements.chatWidget.classList.toggle("d-none", !shouldOpen);
  if (shouldOpen) {
    elements.chatInput.focus();
  }
}

function rotateBackgrounds() {
  let index = 0;

  const applyBackground = (src) => {
    elements.heroBackdrop.style.backgroundImage = `
      radial-gradient(circle at top left, rgba(229, 9, 20, 0.34), rgba(20, 20, 20, 0.18) 34%, rgba(20, 20, 20, 0.08) 60%),
      linear-gradient(90deg, rgba(9, 9, 9, 0.42), rgba(9, 9, 9, 0.18)),
      linear-gradient(180deg, rgba(4, 4, 4, 0.08), rgba(20, 20, 20, 0.92)),
      url("${src}")
    `;
  };

  applyBackground(state.backgrounds[0]);
  window.setInterval(() => {
    index = (index + 1) % state.backgrounds.length;
    applyBackground(state.backgrounds[index]);
  }, 9000);
}

function resetAndRefresh() {
  state.offset = 0;
  state.lastResults = [];
  state.modalMovie = null;
  state.industry = getSelectedIndustry();
  state.cache.clear();
  loadCuratedRows();
  searchMovies();
}

const debouncedLiveSearch = debounce(() => {
  state.offset = 0;
  searchMovies();
}, 650);

elements.searchForm.addEventListener("submit", (event) => {
  event.preventDefault();
  state.offset = 0;
  state.industry = getSelectedIndustry();
  searchMovies();
});

elements.loadMoreBtn.addEventListener("click", () => {
  state.offset += state.nResults;
  searchMovies({ append: true });
});

elements.showSimilarBtn.addEventListener("click", () => {
  if (state.modalMovie) {
    showSimilar(state.modalMovie.id);
  }
});

elements.genreSelect.addEventListener("change", resetAndRefresh);
elements.yearRangeSelect.addEventListener("change", resetAndRefresh);
elements.ratingSelect.addEventListener("change", resetAndRefresh);
elements.queryInput.addEventListener("input", debouncedLiveSearch);
elements.industryInputs.forEach((input) => input.addEventListener("change", resetAndRefresh));

elements.resultsGrid.addEventListener("click", handleCardAction);
elements.recommendedRow.addEventListener("click", handleCardAction);
elements.trendingRow.addEventListener("click", handleCardAction);
elements.sciFiRow.addEventListener("click", handleCardAction);
elements.topRatedRow.addEventListener("click", handleCardAction);
elements.similarRow.addEventListener("click", handleCardAction);

elements.chatToggle.addEventListener("click", () => toggleChat());
elements.chatClose.addEventListener("click", () => elements.chatWidget.classList.add("d-none"));

elements.chatForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = elements.chatInput.value.trim();
  if (!message) {
    return;
  }

  elements.chatInput.value = "";
  await sendChatMessage(message);
});

elements.chatMessages.addEventListener("click", (event) => {
  const button = event.target.closest(".chat-suggestion");
  if (!button) {
    return;
  }

  openMovieModal(button.dataset.movieId);
});

window.addEventListener("DOMContentLoaded", async () => {
  state.industry = getSelectedIndustry();
  rotateBackgrounds();
  addChatMessage("assistant", "Hi, I am Goku. Ask me about movies, directors, genres, or similar recommendations.");
  await loadCuratedRows();
  await searchMovies();
});
