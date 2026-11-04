from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
wf={
 'source_id':'wordfreq-3.1.1','publisher':'Robyn Speer; rspeer/wordfreq','status':'selected',
 'url':'https://pypi.org/project/wordfreq/3.1.1/','documentation_url':'https://github.com/rspeer/wordfreq','version':'3.1.1',
 'publication_date':'2023-11-21','retrieved_at':'2026-11-04','artifact':{'package_member':'wordfreq/data/large_zh.msgpack.gz','sha256':'e079d7aaff1cfb92874850cb3ffbc7b611af939d9d671c1cbda932d968467cdd','bytes':1773909,'redistribution_strategy':'Reproduce from pinned package; do not require temporary local installation paths.'},
 'corpus_domains':['Wikipedia','OPUS OpenSubtitles 2018 and SUBTLEX','NewsCrawl 2014 and GlobalVoices','Google Books Ngrams 2012','OSCAR web','Twitter','Jieba dictionary frequencies'],
 'observation_period':'Heterogeneous source periods; current upstream README describes overall snapshot through about 2021. No single observation interval or exact Chinese sampling-date table established.',
 'language':'zh; primarily Mandarin vocabulary','scripts':['Simplified Chinese','Traditional Chinese, normalized by source'],
 'geographic_scope':'Mixed source origins; no balanced geographic sampling claim.',
 'tokenization':'Chinese corpus segmentation uses jieba. Exact upstream build-time jieba version is not established by the wheel metadata; retrieval reads fixed frequency bins without retokenizing.',
 'normalization':'Source converts traditional characters to simplified character equivalents even where inappropriate in context (upstream calls this Oversimplified Chinese). Canonical lexical forms must be checked independently.',
 'combination_method':'Upstream figure-skating metric: discard highest and lowest source frequency for each word, average remaining frequencies, rescale to sum to one. Downstream curriculum does not recombine sources.',
 'frequency_measure':'Estimated token frequency stored in centibel bins; not observed raw counts or sense frequencies. Zipf=log10(frequency)+9. Ties follow source within-bin Unicode order.',
 'licenses':{'code':'Apache-2.0','data':'CC-BY-SA-4.0'},
 'license_url':'https://creativecommons.org/licenses/by-sa/4.0/',
 'attribution':['Robyn Speer; wordfreq 3.1.1; https://github.com/rspeer/wordfreq','Preserve complete bundled METADATA License/Citations sections, including upstream contributors.','OpenSubtitles: https://www.opensubtitles.org/','Qing Cai and Marc Brysbaert (2010), SUBTLEX-CH, https://doi.org/10.1371/journal.pone.0010729; SUBTLEX is freely available data.'],
 'permitted_use':'Distribution and adaptation under stated licenses, including commercial use with attribution and ShareAlike requirements for derived data. Package author reports permission for SUBTLEX any-purpose inclusion through wordfreq.',
 'unresolved_restrictions':['Current upstream README explicitly discourages CSV conversion, including external attribution; retain full attribution/provenance and executable package dependency. Confirm final redistribution format before learner-facing publication.','Jieba frequency wordlist provenance is explicitly unknown to upstream. This does not establish independent clearance of every underlying corpus.'],
 'limitations':['Mixed text-domain ranking, not spontaneous spoken Mandarin frequency.','Snapshot is not current 2026 language frequency.','Canonical spellings cannot be taken uncritically from normalized keys.','Word segmentation and normalization can collapse distinctions; dictionary senses and contextual pronunciations must remain separate.','All Mandarin learners do not know the same supporting vocabulary at a given rank.'],
 'evidence':[{'path':'evidence/wordfreq-3.1.1-METADATA','sha256':sha(ROOT/'evidence/wordfreq-3.1.1-METADATA')},{'path':'evidence/wordfreq-3.1.1-LICENSE.txt','sha256':sha(ROOT/'evidence/wordfreq-3.1.1-LICENSE.txt')}]
}
sub={
 'source_id':'subtlex-ch-2010','publisher':'Qing Cai and Marc Brysbaert, Ghent University','status':'comparison_only',
 'url':'https://www.ugent.be/pp/experimentele-psychologie/en/research/documents/subtlexch/overview.htm','article_url':'https://doi.org/10.1371/journal.pone.0010729',
 'version':'2010 publication; direct WF ZIP snapshot if retrieved','publication_date':'2010-06-02','retrieved_at':'2026-11-04',
 'artifact_url':'https://www.ugent.be/pp/experimentele-psychologie/en/research/documents/subtlexch/subtlexchwf.zip',
 'corpus_domains':['film subtitles','television subtitles'],'observation_period':'Collected before 2010 publication; exact media-year range unresolved.',
 'language':'Mandarin Chinese','script':'Simplified Chinese','geographic_scope':'Subtitle websites in mainland China; content includes translations.',
 'tokenization':'ICTCLAS 2009Share, PKU POS tag set; deduplicated subtitle contexts, non-Chinese cleaning described in primary paper.',
 'normalization':'Text SRT subtitles; word and character counts are separate datasets.',
 'measure':'Word counts, per-million frequency, contextual diversity; 99,121 word forms in paper, 33.5 million word tokens, 6,243 contexts.',
 'license':'Article CC Attribution; direct dataset commercial redistribution status not independently cleared.',
 'attribution':'Cai Q, Brysbaert M (2010). SUBTLEX-CH: Chinese Word and Character Frequencies Based on Film Subtitles. PLoS ONE 5(6):e10729.',
 'permitted_use':'Primary site explicitly invites research use; broader rights for wordfreq inclusion documented separately in wordfreq METADATA.',
 'unresolved_restrictions':['Do not assume article license or third-party CC BY claims alone clear standalone table commercial redistribution.'],
 'limitations':['Scripted/translated screen dialogue is not spontaneous conversation.','Topic and media selection bias.','Segmentation/POS ambiguity; frequency is not sense frequency.'],
 'evidence_status':'Primary site/article methods read; direct WF ZIP inspected. GB18030-compatible table has 99,121 rows plus three header rows; total word count 33,546,516. See evidence/subtlex-inspection.json.'
}
p=ROOT/'snapshots/SUBTLEX-CH-WF.zip'
if p.exists():sub['artifact']={'path':'snapshots/SUBTLEX-CH-WF.zip','sha256':sha(p),'bytes':p.stat().st_size}
lei={
 'source_id':'leipzig-chinese-unpinned','publisher':'Leipzig University, Leipzig Corpora Collection','status':'not_selected_access_and_rights_unresolved',
 'url':'https://wortschatz.uni-leipzig.de/en/download','terms_url':'https://wortschatz.uni-leipzig.de/en/usage','version':None,'retrieved_at':'2026-11-04',
 'artifact':None,'corpus_domains':'Candidate news/web corpora; exact Chinese artifact not verified.','observation_period':None,'language':'Chinese candidate','script':None,'geographic_scope':None,'tokenization':None,'normalization':None,
 'license':'unresolved','attribution':'Leipzig Corpora Collection, Leipzig University; exact required citation pending artifact selection.',
 'permitted_use':'None established for this project; not imported.',
 'unresolved_restrictions':['Both primary terms and download pages returned Anubis challenge. Third-party license summaries conflict (CC BY versus CC BY-NC); no clearance inferred.'],
 'limitations':['Artifact contents, exact Chinese years, tokenizer and commercial rights not inspected. This is an access-blocked candidate, not a validated comparison corpus.'],
 'evidence_status':'Attempted primary pages returned access challenge; no bypass attempted.'
}
(ROOT/'source-records.json').write_text(json.dumps({'research_version':'freq-research-1.0.0','sources':[wf,sub,lei]},ensure_ascii=False,indent=2)+'\n')
