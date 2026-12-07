using System.Reflection;
using DooDesch.Compat;
using HarmonyLib;
using Il2CppScheduleOne.NPCs;

namespace Yoink.Winch
{
    /// <summary>
    /// Game 0.4.8 only. 0.4.8 removed the <c>ragdollStaticTime</c> timer that <see cref="NpcGrip.Tick"/> holds at zero
    /// on 0.4.7; a ragdolled NPC now stands up once <c>NPCMovement.CanRecoverFromRagdoll</c> allows it for several
    /// consecutive checks. This prefix answers "not yet" for every NPC the winch holds. On 0.4.7 the method has no
    /// patch target of interest (the timer path is used), so the patch stays off.
    /// </summary>
    [HarmonyPatch]
    internal static class NpcRecoveryPatch
    {
        private static bool Prepare()
        {
            if (!GameCompat.Is048)
            {
                Core.Log?.Msg("[Grip] game 0.4.7: holding NPCs down through the stand-up timer, CanRecoverFromRagdoll patch off.");
                return false;
            }
            if (TargetMethod() == null)
            {
                Core.Log?.Warning("[Grip] NPCMovement.CanRecoverFromRagdoll not found - held NPCs may stand up while hooked.");
                return false;
            }
            return true;
        }

        private static MethodBase TargetMethod() =>
            GameCompat.FindMethod(typeof(NPCMovement), new[] { "CanRecoverFromRagdoll" }, 0);

        private static bool Prefix(NPCMovement __instance, ref bool __result)
        {
            if (!NpcGrip.IsHeldMovement(__instance)) return true;
            __result = false;
            return false;
        }
    }
}
