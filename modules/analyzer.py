import json
import os
from collections import Counter
from modules.logger import StructuredLogger

logger = StructuredLogger(__name__)

class Analyzer:
    def __init__(self, input_file: str, output_file: str):
        self.input_file = input_file
        self.output_file = output_file

    def run(self):
        """Reads results and generates a summary."""
        if not os.path.exists(self.input_file):
            logger.error(f"Input file not found: {self.input_file}")
            return

        total = 0
        success_count = 0
        scores = []
        errors = Counter()

        try:
            with open(self.input_file, 'r') as f:
                for line in f:
                    try:
                        data = json.loads(line)
                        total += 1
                        
                        if data.get("success"):
                            success_count += 1
                        
                        if "error" in data and data["error"]:
                            errors[data["error"]] += 1
                            
                        # If the test page returned a score we parsed
                        if "score" in data and data["score"] is not None:
                            try:
                                scores.append(float(data["score"]))
                            except (ValueError, TypeError):
                                pass
                                
                    except json.JSONDecodeError:
                        continue

            high_scores = [s for s in scores if s >= 0.9]
            avg_score = sum(scores) / len(scores) if scores else 0.0
            
            summary = {
                "total_runs": total,
                "successful_collections": success_count,
                "success_rate": (success_count / total * 100) if total > 0 else 0,
                "average_score": avg_score,
                "percent_high_score_0_9": (len(high_scores) / len(scores) * 100) if scores else 0,
                "top_errors": dict(errors.most_common(5))
            }

            with open(self.output_file, 'w') as f:
                json.dump(summary, f, indent=2)
            
            logger.info("Analysis complete", summary=summary)

        except Exception as e:
            logger.error("Analysis failed", error=str(e))
