import asyncio
import logging
import os
import shutil

from audio_separator.separator import Separator

# Configure logging
logger = logging.getLogger("audio_separator")
logger.setLevel(logging.INFO)

class WebSocketLogHandler(logging.Handler):
    def __init__(self, callback):
        super().__init__()
        self.callback = callback

    def emit(self, record):
        log_entry = self.format(record)
        if self.callback:
            # Running async callback from sync logging handler context is tricky
            # We can use the existing event loop if possible, or just print for now
            # Best practice for this bridge:
            try:
                loop = asyncio.get_running_loop()
                loop.create_task(self.callback(log_entry))
            except RuntimeError:
                pass 

class SeparatorService:
    def __init__(self):
        self.separator = None
        self.output_dir = "outputs"
        self.log_callback = None

    def initialize_separator(self, log_callback=None, model_file_dir=None):
        """
        Initialize the Separator instance with a custom log handler.
        """
        self.log_callback = log_callback
        
        # Configure logging to capture audio-separator logs
        if log_callback:
            handler = WebSocketLogHandler(log_callback)
            formatter = logging.Formatter('%(message)s')
            handler.setFormatter(formatter)
            logger.addHandler(handler)

        self.separator = Separator(model_file_dir=model_file_dir)

    async def _log(self, message: str):
        if self.log_callback:
            await self.log_callback(message)

    async def separate_audio(self, input_path: str, output_path: str, model_name: str = "htdemucs_6s", output_format: str = "mp3"):
        """
        Real separation process using audio-separator.
        """
        os.makedirs(output_path, exist_ok=True)
        
        # Ensure model filename has extension if it's one of the known YAML models
        if model_name in ["htdemucs_6s", "htdemucs", "htdemucs_ft"] and not model_name.endswith(".yaml"):
            model_name += ".yaml"
            
        # Map friendly names to actual model filenames
        if model_name == "roformer":
            # Using ViperX 1297 (Single-stem vocals)
            model_name = "model_bs_roformer_ep_317_sdr_12.9755.ckpt"

        await self._log(f"Loading model {model_name}...")
        
        try:
            # Load model
            self.separator.load_model(model_filename=model_name)
        except Exception as e:
            await self._log(f"Error loading model: {str(e)}")
            raise e
            
        # Set output format
        self.separator.output_format = output_format.lower()
        
        await self._log(f"Starting separation process (output: {output_format})...")
        
        # Run separation (this is a blocking call, so we might want to run it in an executor if it wasn't already in background task)
        # However, since we are already in a background task (FastAPI BackgroundTasks), 
        # but audio_separator might be CPU bound blocking the event loop.
        # Ideally run_in_executor.
        
        loop = asyncio.get_running_loop()
        
        # Define the sync function to run
        def run_separation_sync():
            return self.separator.separate(input_path)
            
        # Execute in thread pool to avoid blocking async loop
        output_files_relative = await loop.run_in_executor(None, run_separation_sync)
        
        # Move files to correct output directory
        final_output_files = []
        for file in output_files_relative:
            # audio-separator outputs to current working directory by default or we need to configure it
            # Let's check where it outputs. It usually outputs to CWD.
            # We should move them to output_path.
            
            src_path = os.path.abspath(file)
            filename = os.path.basename(file)
            dst_path = os.path.join(output_path, filename)
            
            if os.path.exists(src_path):
                shutil.move(src_path, dst_path)
                final_output_files.append(dst_path)

        # audio_separator's separate() swallows per-file exceptions and returns
        # an empty list, so an empty result here means the separation failed.
        if not final_output_files:
            raise RuntimeError(
                "Separation produced no output files. Check the backend logs for the underlying error."
            )

        await self._log("Separation completed successfully.")
        return final_output_files
