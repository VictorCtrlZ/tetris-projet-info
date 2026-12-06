from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Avg, Count, Max
from django.http.response import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .engine import Tetris
from .models import Score

games = {}


def getGame(request):
    if not request.session.session_key:
        request.session.create()

    sessionId = request.session.session_key
    if sessionId not in games:
        games[sessionId] = Tetris()
    return games[sessionId]


def accueil(request):
    return render(request, "game/accueil.html")


@login_required(login_url="connexion")
def menu(request):
    return render(request, "game/menu.html")


@login_required(login_url="connexion")
def modeSolo(request):
    if not request.session.session_key:
        request.session.create()

    sessionId = request.session.session_key
    games[sessionId] = Tetris()
    return render(request, "game/modeSolo.html")


@login_required(login_url="connexion")
def modeDuel(request):
    return render(request, "game/modeDuel.html")


@login_required(login_url="connexion")
def modeCollaboratif(request):
    return render(request, "game/modeCollaboratif.html")


@login_required(login_url="connexion")
def scoreboard(request):
    ranking = (
        Score.objects.values("user__username")
        .annotate(bestScoreRanking=Max("score"))
        .order_by("-bestScoreRanking", "user__username")
    )
    stats = Score.objects.filter(user=request.user).aggregate(
        totalGames=Count("id"), bestScore=Max("score"), avgScore=Avg("score")
    )
    gameHistory = Score.objects.filter(user=request.user).order_by("-date")
    for game in gameHistory:
        game.min = game.duration // 60
        game.sec = game.duration % 60
    return render(
        request,
        "game/scoreboard.html",
        {"ranking": ranking, "stats": stats, "gameHistory": gameHistory},
    )


def erreur404(request):
    return render(request, "404.html")


def inscription(request):
    return render(request, "game/inscription.html")


def connexion(request):
    return render(request, "game/connexion.html")


def board(request):
    game = getGame(request)
    return JsonResponse(game.toDict())


def left(request):
    game = getGame(request)
    game.left()
    return JsonResponse(game.toDict())


def right(request):
    game = getGame(request)
    game.right()
    return JsonResponse(game.toDict())


def rotate(request):
    game = getGame(request)
    game.rotation()
    return JsonResponse(game.toDict())


def update(request):
    game = getGame(request)
    game.tick(50)
    return JsonResponse(game.toDict())


def fastFall(request):
    game = getGame(request)
    game.setFastFall(request.GET.get("on") == "true")
    return JsonResponse(game.toDict())


def restart(request):
    if not request.session.session_key:
        request.session.create()
    sessionId = request.session.session_key
    games[sessionId] = Tetris()
    return JsonResponse(games[sessionId].toDict())


def loginPage(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        if not User.objects.filter(username=username).exists():
            messages.error(request, "Login incorrect")
            return redirect("connexion")

        user = authenticate(request, username=username, password=password)
        if user is None:
            messages.error(request, "Mot de passe incorrect")
            return redirect("connexion")
        else:
            login(request, user)
            return redirect("menu")
    return render(request, "game/connexion.html")


def inscriptionPage(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = User.objects.filter(username=username)

        if user.exists():
            messages.error(request, "Nom déjà utilisé")
            return redirect("inscription")

        user = User.objects.create_user(username=username, password=password)

        messages.info(request, "Compte créé")
        return redirect("inscription")
    return render(request, "game/inscription.html")


def logoutPage(request):
    logout(request)
    return redirect("connexion")


@login_required(login_url="connexion")
@require_POST
def saveScore(request):
    score = request.POST.get("score")
    duration = request.POST.get("duration")
    Score.objects.create(user=request.user, score=score, duration=duration)
    return JsonResponse({"success": True})
