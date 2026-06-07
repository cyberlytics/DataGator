<div class="grid grid-cols-[2fr_3fr_2fr] gap-6 h-[calc(100vh-3rem)]">
   <!-- Tree view of data -->
  <div class="text-white">
    <h2>Column 1</h2>
  </div>
  
  <!-- Chat interface -->
  <div class="flex flex-col bg-[var(--white_background)] rounded-[2rem] p-8">
    
    <div class="flex-grow">
    </div>
    
    <div class="flex items-center border-4 border-[var(--light_blue)] rounded-[1.5rem] py-3 px-5 gap-4">
      <button class="text-2xl text-[var(--navy)] cursor-pointer border-none bg-transparent p-0">
      ☰
      </button>

      <input 
        type="text" 
        placeholder="Write a message..." 
        class="flex-grow border-none bg-transparent text-xl text-[var(--navy)] focus:ring-0 placeholder:text-[var(--light_blue)]/70"   
      />
      
      <button class="text-2xl text-[var(--navy)] cursor-pointer border-none bg-transparent p-0">
        ➤
      </button>
    </div>
  </div>

  <!-- Data visibility -->
  <div class="text-white">
    <h2>Column 3</h2>
  </div>
</div>