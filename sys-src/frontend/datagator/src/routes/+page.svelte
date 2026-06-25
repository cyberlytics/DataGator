<script lang="ts">
  import { tick } from 'svelte';
  import { marked } from 'marked';
  
  const examplePlot = {
    "data":[{"x":["2026-01","2026-02","2026-03"],"y":[15200.5,18400.0,21000.75],"type":"bar"}],
    "layout":{"xaxis":{"type":"category"},"template":{"data":{"histogram2dcontour":[{"type":"histogram2dcontour","colorbar":{"outlinewidth":0,"ticks":""},"colorscale":[[0.0,"#0d0887"],[0.1111111111111111,"#46039f"],[0.2222222222222222,"#7201a8"],[0.3333333333333333,"#9c179e"],[0.4444444444444444,"#bd3786"],[0.5555555555555556,"#d8576b"],[0.6666666666666666,"#ed7953"],[0.7777777777777778,"#fb9f3a"],[0.8888888888888888,"#fdca26"],[1.0,"#f0f921"]]}],"choropleth":[{"type":"choropleth","colorbar":{"outlinewidth":0,"ticks":""}}],"histogram2d":[{"type":"histogram2d","colorbar":{"outlinewidth":0,"ticks":""},"colorscale":[[0.0,"#0d0887"],[0.1111111111111111,"#46039f"],[0.2222222222222222,"#7201a8"],[0.3333333333333333,"#9c179e"],[0.4444444444444444,"#bd3786"],[0.5555555555555556,"#d8576b"],[0.6666666666666666,"#ed7953"],[0.7777777777777778,"#fb9f3a"],[0.8888888888888888,"#fdca26"],[1.0,"#f0f921"]]}],"heatmap":[{"type":"heatmap","colorbar":{"outlinewidth":0,"ticks":""},"colorscale":[[0.0,"#0d0887"],[0.1111111111111111,"#46039f"],[0.2222222222222222,"#7201a8"],[0.3333333333333333,"#9c179e"],[0.4444444444444444,"#bd3786"],[0.5555555555555556,"#d8576b"],[0.6666666666666666,"#ed7953"],[0.7777777777777778,"#fb9f3a"],[0.8888888888888888,"#fdca26"],[1.0,"#f0f921"]]}],"contourcarpet":[{"type":"contourcarpet","colorbar":{"outlinewidth":0,"ticks":""}}],"contour":[{"type":"contour","colorbar":{"outlinewidth":0,"ticks":""},"colorscale":[[0.0,"#0d0887"],[0.1111111111111111,"#46039f"],[0.2222222222222222,"#7201a8"],[0.3333333333333333,"#9c179e"],[0.4444444444444444,"#bd3786"],[0.5555555555555556,"#d8576b"],[0.6666666666666666,"#ed7953"],[0.7777777777777778,"#fb9f3a"],[0.8888888888888888,"#fdca26"],[1.0,"#f0f921"]]}],"surface":[{"type":"surface","colorbar":{"outlinewidth":0,"ticks":""},"colorscale":[[0.0,"#0d0887"],[0.1111111111111111,"#46039f"],[0.2222222222222222,"#7201a8"],[0.3333333333333333,"#9c179e"],[0.4444444444444444,"#bd3786"],[0.5555555555555556,"#d8576b"],[0.6666666666666666,"#ed7953"],[0.7777777777777778,"#fb9f3a"],[0.8888888888888888,"#fdca26"],[1.0,"#f0f921"]]}],"mesh3d":[{"type":"mesh3d","colorbar":{"outlinewidth":0,"ticks":""}}],"scatter":[{"fillpattern":{"fillmode":"overlay","size":10,"solidity":0.2},"type":"scatter"}],"parcoords":[{"type":"parcoords","line":{"colorbar":{"outlinewidth":0,"ticks":""}}}],"scatterpolargl":[{"type":"scatterpolargl","marker":{"colorbar":{"outlinewidth":0,"ticks":""}}}],"bar":[{"error_x":{"color":"#2a3f5f"},"error_y":{"color":"#2a3f5f"},"marker":{"line":{"color":"#E5ECF6","width":0.5},"pattern":{"fillmode":"overlay","size":10,"solidity":0.2}},"type":"bar"}],"scattergeo":[{"type":"scattergeo","marker":{"colorbar":{"outlinewidth":0,"ticks":""}}}],"scatterpolar":[{"type":"scatterpolar","marker":{"colorbar":{"outlinewidth":0,"ticks":""}}}],"histogram":[{"marker":{"pattern":{"fillmode":"overlay","size":10,"solidity":0.2}},"type":"histogram"}],"scattergl":[{"type":"scattergl","marker":{"colorbar":{"outlinewidth":0,"ticks":""}}}],"scatter3d":[{"type":"scatter3d","line":{"colorbar":{"outlinewidth":0,"ticks":""}},"marker":{"colorbar":{"outlinewidth":0,"ticks":""}}}],"scattermap":[{"type":"scattermap","marker":{"colorbar":{"outlinewidth":0,"ticks":""}}}],"scattermapbox":[{"type":"scattermapbox","marker":{"colorbar":{"outlinewidth":0,"ticks":""}}}],"scatterternary":[{"type":"scatterternary","marker":{"colorbar":{"outlinewidth":0,"ticks":""}}}],"scattercarpet":[{"type":"scattercarpet","marker":{"colorbar":{"outlinewidth":0,"ticks":""}}}],"carpet":[{"aaxis":{"endlinecolor":"#2a3f5f","gridcolor":"white","linecolor":"white","minorgridcolor":"white","startlinecolor":"#2a3f5f"},"baxis":{"endlinecolor":"#2a3f5f","gridcolor":"white","linecolor":"white","minorgridcolor":"white","startlinecolor":"#2a3f5f"},"type":"carpet"}],"table":[{"cells":{"fill":{"color":"#EBF0F8"},"line":{"color":"white"}},"header":{"fill":{"color":"#C8D4E3"},"line":{"color":"white"}},"type":"table"}],"barpolar":[{"marker":{"line":{"color":"#E5ECF6","width":0.5},"pattern":{"fillmode":"overlay","size":10,"solidity":0.2}},"type":"barpolar"}],"pie":[{"automargin":true,"type":"pie"}]},"layout":{"autotypenumbers":"strict","colorway":["#636efa","#EF553B","#00cc96","#ab63fa","#FFA15A","#19d3f3","#FF6692","#B6E880","#FF97FF","#FECB52"],"font":{"color":"#2a3f5f"},"hovermode":"closest","hoverlabel":{"align":"left"},"paper_bgcolor":"white","plot_bgcolor":"#E5ECF6","polar":{"bgcolor":"#E5ECF6","angularaxis":{"gridcolor":"white","linecolor":"white","ticks":""},"radialaxis":{"gridcolor":"white","linecolor":"white","ticks":""}},"ternary":{"bgcolor":"#E5ECF6","aaxis":{"gridcolor":"white","linecolor":"white","ticks":""},"baxis":{"gridcolor":"white","linecolor":"white","ticks":""},"caxis":{"gridcolor":"white","linecolor":"white","ticks":""}},"coloraxis":{"colorbar":{"outlinewidth":0,"ticks":""}},"colorscale":{"sequential":[[0.0,"#0d0887"],[0.1111111111111111,"#46039f"],[0.2222222222222222,"#7201a8"],[0.3333333333333333,"#9c179e"],[0.4444444444444444,"#bd3786"],[0.5555555555555556,"#d8576b"],[0.6666666666666666,"#ed7953"],[0.7777777777777778,"#fb9f3a"],[0.8888888888888888,"#fdca26"],[1.0,"#f0f921"]],"sequentialminus":[[0.0,"#0d0887"],[0.1111111111111111,"#46039f"],[0.2222222222222222,"#7201a8"],[0.3333333333333333,"#9c179e"],[0.4444444444444444,"#bd3786"],[0.5555555555555556,"#d8576b"],[0.6666666666666666,"#ed7953"],[0.7777777777777778,"#fb9f3a"],[0.8888888888888888,"#fdca26"],[1.0,"#f0f921"]],"diverging":[[0,"#8e0152"],[0.1,"#c51b7d"],[0.2,"#de77ae"],[0.3,"#f1b6da"],[0.4,"#fde0ef"],[0.5,"#f7f7f7"],[0.6,"#e6f5d0"],[0.7,"#b8e186"],[0.8,"#7fbc41"],[0.9,"#4d9221"],[1,"#276419"]]},"xaxis":{"gridcolor":"white","linecolor":"white","ticks":"","title":{"standoff":15},"zerolinecolor":"white","automargin":true,"zerolinewidth":2},"yaxis":{"gridcolor":"white","linecolor":"white","ticks":"","title":{"standoff":15},"zerolinecolor":"white","automargin":true,"zerolinewidth":2},"scene":{"xaxis":{"backgroundcolor":"#E5ECF6","gridcolor":"white","linecolor":"white","showbackground":true,"ticks":"","zerolinecolor":"white","gridwidth":2},"yaxis":{"backgroundcolor":"#E5ECF6","gridcolor":"white","linecolor":"white","showbackground":true,"ticks":"","zerolinecolor":"white","gridwidth":2},"zaxis":{"backgroundcolor":"#E5ECF6","gridcolor":"white","linecolor":"white","showbackground":true,"ticks":"","zerolinecolor":"white","gridwidth":2}},"shapedefaults":{"line":{"color":"#2a3f5f"}},"annotationdefaults":{"arrowcolor":"#2a3f5f","arrowhead":0,"arrowwidth":1},"geo":{"bgcolor":"white","landcolor":"#E5ECF6","subunitcolor":"white","showland":true,"showlakes":true,"lakecolor":"white"},"title":{"x":0.05},"mapbox":{"style":"light"}}},"title":{"text":"Example Plot"}}
  }

  // function to scroll to bottom of the chat window
  let chatContainer: HTMLElement | undefined = $state();
  async function scrollToBottom() {
    await tick();
    if(chatContainer) {
      chatContainer.scrollTop = chatContainer.scrollHeight;
    }
  }

  let plotDiv: HTMLElement | undefined = $state();
  $effect(() => {
    if (plotDiv) {
      import('plotly.js-dist-min').then((Plotly) => {
        Plotly.newPlot(plotDiv!, examplePlot.data as any, examplePlot.layout as any)
      })
    }
  })

  let userinput = $state('');
  let chathistory = $state<{sender: string; text: string; timestamp: string}[]>([]);
  let isThinking = $state(false);
  let menuOpen = $state(false);
  let darkMode = $state(false);
  let menuContainer: HTMLElement | undefined = $state();
  let showLeftColumn = $state(true);
  let showRightColumn = $state(true);

  function toggleLeftColumn() {
    showLeftColumn = !showLeftColumn;
  }

  function toggleRightColumn() {
    showRightColumn = !showRightColumn;
  }

  function handleClickOutside(e: MouseEvent) {
    if (menuContainer && !menuContainer.contains(e.target as Node)) {
      menuOpen = false;
    }
  }
  
  $effect(() => {
    if (menuOpen) {
      document.addEventListener('click', handleClickOutside);
      return () => document.removeEventListener('click', handleClickOutside);
    }
  });

  function toggleDarkMode() {
    darkMode = !darkMode;
    if (darkMode) {
      document.documentElement.setAttribute('data-theme', 'dark');
    }
    else {
      document.documentElement.removeAttribute('data-theme');
    }
  }

  function toggleMenu() {
    menuOpen = !menuOpen;
  }

  async function sendMessage(message: string) {
    /**
     * This function sends the user's message to /route_test and awaits the response.
     * Both the user's message and the orchestrator's response are saved in the chat history.
     * Auto scrolls to the newest message.
     */
    if(!message.trim()) return; 
    chathistory.push({sender: 'user', text: message, timestamp: new Date().toLocaleTimeString()});
    userinput = ''; // cleanup text field
    scrollToBottom(); //after user message

    isThinking = true;
    try {
      const response = await fetch('http://localhost:8000/route', {
        method: "POST",
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
          sender: 'user',
          text: message,
          target: 'orchestrator'
        }),
      });
      const result = await response.json();
      if(result.errors){
        throw new Error(result.errors[0].message);
      }
      console.log('Response received:', result.text);
      chathistory.push({sender: result.sender, text: result.text, timestamp: new Date().toLocaleTimeString()});
      scrollToBottom(); // after response
    }catch(error){
      // save error message in chat history instead of response
      console.error('Connection to Orchestrator failed.', error);
      chathistory.push({sender: 'orchestrator', text: 'There was an error reaching DataGator. Please try again later. We apologize for the inconvenience.', timestamp: new Date().toLocaleTimeString()})
      scrollToBottom();
    }finally{
      isThinking = false;
    }
  }

  // database schema: dictionary with the tablename as key and the values are a dictionary containing the columns with their name, type, and nullability
  let databaseschema = $state<{[tablename: string]: {column: string, type: string, nullable: boolean}[]}>({});
  let databaseconnected = $state(false);
  let openTables = $state<Set<string>>(new Set());

  async function fetchDatabaseSchema(){
    /**
     * This function connects to /route_database and fetches the database schema (the tables and their columns).
     * It is used to fill the left column of the page.
     */
    try {
      const response = await fetch('http://localhost:8000/route_database')
      if(response.ok){
        databaseschema = await response.json();
        console.log('Database schema fetched successfully');
        databaseconnected = true;
      } else {
        databaseconnected = false;
        throw new Error(`Failed to fetch database schema: ${response.status}`);
      }
    } catch (error) {
      console.error('Failed to fetch database schema', error);
    }
  }

  function toggleTable(tablename: string){
    /**
     * This function toggles whether a table is open (column information displayed) or closed (column information collapsed).
     * It takes the tablename of the table that is supposed to close/open.
     */
    const updated = new Set(openTables);
    if(updated.has(tablename)){
      updated.delete(tablename);
    } else {
      updated.add(tablename);
    }
    openTables = updated;
  }

  // fetch the Database Schema when the website is created for the first time
  $effect(() => {
    fetchDatabaseSchema();
  })
  
</script>


<div class="grid grid-cols-[2fr_3fr_2fr] h-screen overflow-hidden">
  <!-- Tree view of data-->
  <!-- First list shows the tables available. Clicking on a table name opens a secondary list of columns in that table with their corresponding type and nullability. -->
  <div class="h-full flex flex-col bg-[var(--outer_column)] p-8 overflow-y-auto border-[var(--border_color)]">
    <div class="flex-grow overflow-y-auto pr-1">
      <!-- collapse left column on button click -->
      <div class="flex justify-end">
        <button class="cursor-pointer border-none bg-transparent p-0" onclick={() => toggleLeftColumn()}>
          <img width="40" height="40" src={showLeftColumn ? "https://img.icons8.com/ios/50/open-pane.png" : "https://img.icons8.com/ios/50/close-pane.png"} alt={showLeftColumn ? "open-pane" : "close-pane"}/>
        </button>
      </div>
      {#if showLeftColumn}
        <h1 class="text-2xl text-(--navy) mb-4"><strong>Tables in Database:</strong></h1>
        <!-- Display Error message if the database has no connetion. -->
        {#if !databaseconnected}
          <div class="rounded-2xl px-4 py-2 bg-(--think-orange) text-(--navy)">
            Sorry, we are currently unable to reach the database. Our team is working hard to fix this.
          </div>
        {/if}
        <!-- File System like Tree View of the Database Tables -->
        <ul class="list-disc">
          {#each Object.entries(databaseschema) as table}
            <!-- button icon changes whether table information is collapsed or not -->
            <li class="mb-2">
              <button class="text-xl text-(--navy) cursor-pointer border-none bg-transparent p-0" onclick={() => toggleTable(table[0])}>
                {#if !openTables.has(table[0])}➤ <strong>{table[0]}</strong>{/if}
                {#if openTables.has(table[0])}▼ <strong>{table[0]}</strong>{/if}
              </button>

              <!-- if the table is opened -> iterate over the table's columns and display them with their information below the table name-->
              {#if openTables.has(table[0])}
                <ul class="list-disc pl-12">
                  {#each table[1] as column}
                    <li class="text-(--navy) text-xl mb-2"> <strong>{column.column}:</strong> {column.type}, {column.nullable ? 'nullable' : 'required'}</li>
                  {/each}
                </ul>
              {/if}
            </li>
          {/each}
        </ul>
      {/if}

    </div>
  </div>


<!-- Chat interface -->
  <div class="h-full flex flex-col bg-[var(--white_background)] p-8 overflow-hidden border-x-2 border-[var(--border_color)]">
    <!-- Chat Display: chat bubbles on the left and right depending on who sent the message (user vs. DataGator) -->
    <div bind:this={chatContainer} class="flex-grow overflow-y-auto pr-1">
      {#each chathistory as msg}
        <div class={msg.sender ==='user' ? 'flex justify-end mb-2' : 'flex justify-start mb-2'}>
          <!-- User chat bubble -->
          {#if msg.sender ==='user'}
            <div class='rounded-2xl px-4 py-2 bg-(--navy) text-(--white_background) max-w-[85%] wrap-break-words'>
              <strong>You</strong><br>
              {msg.text}
            </div>
          <!-- DataGator chat bubble: renders the markdown reply as html -->
          {:else}
            <div class='rounded-2xl px-4 py-2 bg-(--light_blue) text-(--white_background) max-w-[85%] wrap-break-words'>
              <strong>DataGator</strong><br>
              {@html marked.parse(msg.text)}
            </div>
          {/if}
        </div>
        <div class={msg.sender ==='user' ? 'flex justify-end mb-2 opacity-50' : 'flex justify-start mb-2 opacity-50'}>{msg.timestamp}</div>
      {/each}
      {#if isThinking}
        <div class="flex justify-start mt-2">
          <div class="rounded-2x1 px-4 py-2 bg-[var(--think-orange)] text-white">
          DataGator is thinking...
          </div>
        </div>
      {/if}
    </div>

    <!-- User Text Input Field -->
    <div bind:this={menuContainer} class="flex items-end border-4 border-[var(--light_blue)] rounded-[1.5rem] py-3 px-5 gap-4 relative flex-shrink-0 shadow-xl">
      <button 
        class="text-2xl text-[var(--navy)] cursor-pointer border-none bg-transparent p-0 mb-1 relative"
        onclick={toggleMenu}
      >
      ☰
      </button>

      <!-- Dropdown Menu -->
      {#if menuOpen}
        <div class="absolute bottom-full left-0 mb-2 w-64 bg-[var(--white_background)] border-2 border-[var(--light_blue)] rounded-2xl shadow-md z-50 p-6">
          <!-- Menu Item: Dark Mode Toggle -->
          <div class="flex items-center justify-between">
            <span class="text-[var(--navy)] font-medium text-lg">Dark Mode</span>
            <!-- Toggle Switch -->
            <button
              onclick={() => toggleDarkMode()}
              title="Toggle dark mode"
              class={`relative inline-flex w-14 h-8 rounded-full transition-colors ${
                darkMode ? 'bg-[var(--think-orange)]' : 'bg-[var(--light_blue)]'
              }`}
            >
              <span
                class={`absolute top-1 left-1 w-6 h-6 bg-white rounded-full transition-transform ${
                  darkMode ? 'translate-x-6' : 'translate-x-0'
                }`}
              ></span>
            </button>
          </div>
        </div>
      {/if}
      
      <!-- Input text field recalculates size whenever text gets written (through oninput); pressing Enter also sends the message-->
      <textarea 
        placeholder="Write a message..." 
        rows="1"
        oninput={(e) => { 
          const target = e.currentTarget; 
          target.style.height = 'auto'; 
          target.style.height = `${target.scrollHeight}px`; 
        }}
        onkeydown={(e) => {
          if (e.key === 'Enter') {
            sendMessage(userinput);
            e.preventDefault();
        }
        }}
        bind:value={userinput}
        class="flex-grow border-none bg-transparent text-xl text-[var(--navy)] focus:ring-0 placeholder:text-[var(--light_blue)]/70 resize-none max-h-32 overflow-y-auto outline-none py-1"
      ></textarea>
      
      <button class="text-2xl text-[var(--navy)] cursor-pointer border-none bg-transparent p-0" onclick={() => sendMessage(userinput)}>
        ➤
      </button>
    </div>
  </div>


  <!-- Plot Column -->
  <div class="h-full flex flex-col bg-[var(--outer_column)] p-8 overflow-y-auto">
    <!-- collapse right column on button click -->
    <div class="flex justify-start">
      <button class="cursor-pointer border-none bg-transparent p-0" onclick={() => toggleRightColumn()}>
        <img width="40" height="40" src={showRightColumn ? "https://img.icons8.com/ios/50/close-pane.png" : "https://img.icons8.com/ios/50/open-pane.png"} alt={showRightColumn ? "open-pane" : "close-pane"}/>
      </button>
    </div>
    {#if showRightColumn}
      <h1 class="text-2xl text-(--navy) mb-4"><strong>Plots created by DataGator:</strong></h1>
      <div bind:this={plotDiv}></div>
    {/if}
  </div>
</div>