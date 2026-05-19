const fs = require('fs');

async function fetchMonsters() {
    const monsters = [];
    const maxConcurrent = 10; // lower concurrency to be safe against rate limits
    const startId = 1001;
    const endId = 1682;
    
    console.log(`Starting to fetch monsters from ${startId} to ${endId}...`);

    for (let i = startId; i <= endId; i += maxConcurrent) {
        const promises = [];
        for (let j = i; j < i + maxConcurrent && j <= endId; j++) {
            promises.push(
                fetch(`https://ragnapi.com/api/v1/old-times/monsters/${j}`)
                    .then(res => {
                        if (res.ok) return res.json();
                        if (res.status === 404) return null; // Ignore missing monsters
                        console.warn(`Failed to fetch ${j}: ${res.status} ${res.statusText}`);
                        return null;
                    })
                    .catch(e => {
                        console.error(`Error fetching ${j}: ${e.message}`);
                        return null;
                    })
            );
        }
        
        const results = await Promise.all(promises);
        for (let j = 0; j < results.length; j++) {
            if (results[j]) {
                monsters.push(results[j]);
            }
        }
        
        console.log(`Fetched up to ${Math.min(i + maxConcurrent - 1, endId)}...`);
        // Sleep to avoid overwhelming the server
        await new Promise(resolve => setTimeout(resolve, 200));
    }
    
    fs.writeFileSync('monsters.json', JSON.stringify(monsters, null, 2));
    console.log(`\nSuccess! Saved ${monsters.length} monsters to monsters.json`);
}

fetchMonsters();
