"""KANT NEXT DevDesk RAG. 이 파일의 빈칸만 작성하세요."""
from qdrant_client import models

import support
import re


def todo(message):
    raise NotImplementedError(message)

"""
convert_enter_space : 엔터키를 띄어쓰기로 바꾼걸 여러개의 띄어쓰기가 있으면 한개로 바꿈.
"""
def normalize_enter_space(message):
    normalized_text= re.sub(r"\s+", " ", message.replace("\n", " ").strip())  # 여러개의 띄어쓰기를 한개의 띄어쓰기로 변환
    return normalized_text
"""
sample document
{
    "document_id": "vpn",
    "title": "VPN 원격 접속",
    "category": "access",
    "status": "current",
    "source": "devdesk://vpn/current",
    "file": "raw/vpn.txt",
    "paragraphs": [
        "KANT NEXT | 내 부 문서",
        "VPN 원격 접속을 사용하려면 보안팀에 승인을 요청해야 합니다. 승인 후 회사 계정으로 로그인하고 다중 인증을 완료합니다.",
        "VPN 연결이 끊기면 먼저 네트워크 상태를 확인합니다. 문제가 계속되면 오 류 시각과 화면을 개발지원팀에 전달합니다.",
        "VPN 연결이 끊기면 먼저 네트워크 상태를 확인합니다. 문제가 계속되면 오류 시각과 화면을 개발지원팀에 전달합니다.\n"
    ]
}


document_id, 
title, 
category, 
status, 
source

chunk_id
text
"""
def chunking_data(number, normalized_text, document):
    chunk_data = {
        "document_id": document["document_id"],
        "title": document["title"],
        "category": document["category"],
        "status": document["status"],
        "source": document["source"],
        ### 상단 : 원문, 하단 : 추가항목
        "chunk_id": document["document_id"] + ":" + str(number),
        "text": normalized_text,
    }

    return chunk_data



# 필수 1. 문서를 저장하고 현행 자료만 검색하기
def prepare_chunks(documents):
    chunks = []
    for document in documents:
        seen = set()
        number = 0
        for paragraph in document["paragraphs"]:
            text = normalize_enter_space(paragraph)
            if not text or text == "KANT NEXT | 내부 문서" or text in seen:
                continue
            seen.add(text)
            # print("text 내용확인", text)
            # print("document 내용확인 :", document)
            chunk = chunking_data(number, text, document)
            chunks.append(chunk)
            number += 1
    # 이유: 문단을 유지하는 이유 : 원본메타데이터 보관 및 추후 사용을위해, 보존해야 할 메타데이터 : document_id, title, category, status, source
    return chunks


def build_index(chunks, embedder):
    texts = ["passage: " + row["title"] + "\n" + row["text"] for row in chunks]
    # print("chunks :", chunks)
    # print("embedder :", embedder)
    vectors = embedder.encode(texts, normalize_embeddings=True)
    client = support.empty_store(len(vectors[0]))
    points = []
    for i, (row, vector) in enumerate(zip(chunks, vectors, strict=True)):
        #point = todo("i, vector, row를 Qdrant PointStruct에 연결하세요.")
        point = models.PointStruct(id = i, vector = list(vector), payload = row)
        # id=point.id, vector=point.vector or {}, payload=point.payload or {}
        points.append(point)
    client.upsert(collection_name="devdesk", points=points, wait=True)
    return client


def search(client, embedder, question, category, top_k=2):
    if type(top_k) is not int or not 1 <= top_k <= 5:
        raise ValueError("top_k는 1~5의 정수여야 합니다.")
    vector = embedder.encode(["query: " + question], normalize_embeddings=True)[0]
    must = [
        models.FieldCondition(
            key="status",
            #key="status",
            match=models.MatchValue(value="current"),
        ),
        models.FieldCondition(
            key="category",
            #key="category",
            match=models.MatchValue(value=category),
        ),
    ]
    scope = models.Filter(must=must)
    hits = client.query_points(collection_name="devdesk", query=list(vector),
                               query_filter=scope, limit=top_k, with_payload=True).points
    return [{**hit.payload, "score": hit.score} for hit in hits]

"""
def rewrite_query(question, aliases):
    rewritten = question
    for alias, formal_name in aliases.items():
        rewritten = todo("현재 문자열에서 alias를 formal_name으로 바꾸세요.")
    return rewritten

"""
# 필수 2. 별칭 검색을 개선하고 답변을 비교하기
def rewrite_query(question, aliases):
    rewritten = question
    # print("question : ", question)
    # print("aliases : ", aliases)
    for alias, formal_name in aliases.items():
        # print("alias :", alias)
        # print("formal_name :", formal_name)
        #text.replace("apple", "orange")
        rewritten = rewritten.replace(alias, formal_name)
    return rewritten


def answer_question(question, rows, generate):
    if not rows:
        return {"answer": "확인할 문서가 없습니다.", "citations": [], "needs_human": True}
    # print("question :", question)
    # print("rows :", rows)
    # print("generate :", generate)
    context = ""
    for row in rows:
        context = "\n\n".join(
            f'[{row["chunk_id"]}] {row["text"]}'
            for row in rows
        )
    # print("context : ", context)
    reply = support.validate_shape(generate(question, context))
    # print("reply :", reply)
    allowed = {row["chunk_id"] for row in rows}
    # print("allowed :", allowed)
    #if todo("검색 결과에 없는 출처가 하나라도 있는지 검사하세요."):
    # print("여기문제?", reply["citations"])
    if not set(reply["citations"]).issubset(allowed):  # 출처가 공백인경우
        raise ValueError("검색하지 않은 출처가 있습니다.")
    if reply["needs_human"] == bool(reply["citations"]):
        raise ValueError("답변에는 출처가 필요하며 담당자 확인에는 출처를 비웁니다.")
    return reply

"""
question_id
question
category
reference_answer
relevant_document_ids
required_terms
"""
def make_golden():
    return [
        {"question_id":"deploy_one","question":"초록문 사용시 어떤팀에 승인요청해야하나요?","category":"access","reference_answer":"VPN 원격 접속을 사용하려면 보안팀에 승인을 요청해야 합니다.","relevant_document_ids":["vpn"],"required_terms":["보안팀"]},
        {"question_id":"deploy_two","question":"초록문 결제문서 양식은 어디에 있나요?","category":"access","reference_answer":"VPN 원격 접속 양식은 없습니다.","relevant_document_ids":[],"required_terms":[]}
    ]



def measure(case, rows, reply):
    print("들어온거확인")
    expected = set(case["relevant_document_ids"])
    found = {row["document_id"] for row in rows}
    print("expected", expected)
    print("found", found)
    recall = todo("필요한 문서 중 찾은 비율을 계산하세요. 필요한 문서가 없으면 None입니다.")
    answer_ok = (all(term in reply["answer"] for term in case["required_terms"])
                 and not reply["needs_human"]) if expected else reply["needs_human"]
    failure = "없음"
    if expected and recall < 1:
        failure = "검색 누락"
    elif not answer_ok:
        failure = "답변 확인 필요" if expected else "보류 실패"
    # 관측: 실제 evaluate 결과에서 개선, 악화 질문과 답변 본문을 확인해 기록합니다.
    return {"document_recall": recall, "answer_check": bool(answer_ok), "failure": failure}


# 선택 심화 1. 두 검색 순위를 합쳐 근거를 모으기
def fuse_rankings(rankings, top_k=2):
    # 선택 심화: 문제의 RRF 규칙에 맞춰 직접 작성하세요.
    return todo("검색 순위 목록을 RRF 점수로 합치세요.")


if __name__ == "__main__":
    support.cli(globals())
