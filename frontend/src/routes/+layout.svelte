<script lang="ts">
	import favicon from '$lib/assets/favicon.svg';

	let { children } = $props();
</script>

<svelte:head>
	<link rel="icon" href={favicon} />
	<style>
		nav {
			display: flex;
			gap: 1rem;
			padding: 1rem;
			background-color: #f0f0f0;
			border-bottom: 1px solid #ccc;
		}
		nav a {
			text-decoration: none;
			color: #333;
		}
	</style>
</svelte:head>

<header>
	<nav>
		<a href="/">Home</a>
		<a href="/articles">Articles</a>
		<a href="/editors">Editors</a>
		<a href="/events">Events</a>
		<a href="/analysis">Analysis</a>
	</nav>
</header>

<main>
	{@render children?.()}
</main>
