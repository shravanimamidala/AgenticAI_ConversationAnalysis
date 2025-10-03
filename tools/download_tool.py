import os, requests, math

class DownloadTool:
    def run(self, src, filename):
        if os.path.exists(filename):
            return f" Already exists: {filename}"

        try:
            # Use 4MB chunks for faster download
            chunk_size = 8 * 1024 * 1024

            with requests.get(src, stream=True, timeout=120, headers={"Connection": "keep-alive"}) as response:
                response.raise_for_status()

                total = int(response.headers.get("content-length", 0))
                downloaded = 0
                percent = 0

                with open(filename, "wb") as f:
                    for chunk in response.iter_content(chunk_size=chunk_size):
                        if chunk:
                            f.write(chunk)
                            downloaded += len(chunk)
                            new_percent = math.floor(downloaded * 100 / total)
                            if new_percent > percent:
                                percent = new_percent
                                print(f"\r Downloading {os.path.basename(filename)}: {percent}%", end="")

            print(f"\n Download complete: {filename}")
            return f"Downloaded: {filename}"

        except Exception as e:
            print(f"\n Download error: {e}")
            return f"Download failed for {filename}: {e}"