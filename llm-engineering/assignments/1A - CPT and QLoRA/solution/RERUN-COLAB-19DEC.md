# Final rerun on Colab (19-Dec): about 60 min on a T4

Why: the review found three fixable reasons for lost marks, and the fixes change the outputs, so the notebook is run once
more from top to bottom:
- **Step 1 cleaning:** page counters, contents dot leaders, "Work in Progress" stubs and line-end hyphen splits are
  now removed or re-joined. The notebook no longer has to list leftovers.
- **B1 dataset:** both hand reviews are applied. The 6 wrong pairs and 4 near-duplicates the second read found are
  removed, and the "What is the difference between" template is capped at 20%. Result: 190 pairs, all 25 documents,
  every pair checked. The saved 7B outputs are reused, so no generation is needed.
- **B2/B3:** every training answer ends with `<|endoftext|>`, so the adapter learns to stop. Before this fix, 19 of
  39 answers ran on into junk text.

## Steps (BITS Google account, same Drive as before)
1. Upload `Downloads\Assignment_1A_CPT_QLoRA.ipynb` (the new one) to Colab: File → Upload notebook.
2. Runtime → Change runtime type → **T4 GPU**. Then Runtime → **Run all**, and allow the Drive mount.
3. Leave the tab open for about 60 min (CPT alone takes about 35 min). Check two lines:
   - Step 1: `greatest impact on corpus size: ...`
   - B1: `reusing 355 saved passages and generator outputs from 25 documents (generator Qwen/Qwen2.5-7B-Instruct ...`
     If B1 instead prints `generator: Qwen/Qwen2.5-3B-Instruct`, stop and tell me.
4. When the last cell has run: File → Download → **Download .ipynb**. Save it to Downloads.
5. From Drive `llm_assignment_1a/`, download `data/instruction_dataset.jsonl`, `domain_corpus.zip` and the
   `reports/full/` folder (as a zip).

Then I write all 8 inferences from these outputs, run finalize (HTML), update the report and rebuild the submission zip.
